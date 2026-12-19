# High-resolution timing

Subsequence used to count time in 24 pulses to the beat (24 PPQN). Swing,
grooves, humanised timing and every off-grid position were rounded to a
twenty-fourth of a beat: about 21 ms at 120 BPM, which you can hear. Its
`.mid` files were written at 480 ticks to the beat, but each event landed on a
multiple of 20 ticks.

The internal resolution can now be set for each piece, and the default is 960.

```python
composition = subsequence.Composition(bpm=120, ppqn=960, seed=42)   # the default
legacy = subsequence.Composition(bpm=120, ppqn=24, seed=42)         # exactly as before
```

## The four rates

| Argument | Default | What it sets |
|---|---|---|
| `ppqn` | 960 | Pulses to the beat. Where notes, CCs and bends are placed and sent. It must be a positive multiple of 24, at most 32767. The supported list is 24, 48, 96, 192, 240, 480, 960 and 1920; other multiples of 24 also work. |
| `export_ppqn` | `None`, meaning `max(960, ppqn)` | Ticks to the beat in a rendered or recorded `.mid` file. It can be finer or coarser than `ppqn`. |
| `control_ppqn` | 24 | The automation grid. A ramp's `resolution=` counts these steps, so does a glide, and a tempo ramp moves once per step. It must divide `ppqn`. |
| `wake_ppqn` | 24 | The fewest times a beat the real-time clock wakes when nothing is due. It also sets the cell Ableton Link is synced in. It must divide `ppqn`. |

All four are fixed when the piece is made. A rate that does not fit raises
`ValueError` from the constructor, so the piece cannot fail once it is
playing. `Sequencer(...)` takes the same keywords, and
`Pattern(..., pulses_per_beat=, control_ppqn=)` takes the first and third.

These can be read back:
- `composition.ppqn`
- `p.ppqn` inside a pattern, for a pulse-exact offset such as `spacing=4 / p.ppqn`
- `subsequence.timebase.Timebase(ppqn)`, which does every conversion

## Why the cost does not rise 40 times

At 24 PPQN the clock woke on every pulse. At 960 that would be 40 times the
wake-ups for the same music. The clock now jumps from one *due* pulse to the
next. A pulse is due if any of these falls on it:
- the head of the event queue
- a pattern rebuild, a scheduled callback or a callback-sequence step
- a bar line or a beat
- a MIDI clock tick, when it sends clock
- a step of a tempo ramp

The pulses in between are counted, not visited. In real time the clock still
wakes at least `wake_ppqn` times a beat. An event inserted earlier than the
planned wake, a tempo change, a pause or a stop wakes it at once.

- **Render**: jumps straight from due pulse to due pulse, with no wall clock.
- **Real time**: sleeps to each due pulse's time and spins the last
  millisecond, as before. Times are counted from an anchor that moves only
  when the tempo does, so lateness never accumulates.
- **MIDI clock out**: one 0xF8 every `ppqn / 24` pulses, so 24 a beat at any
  resolution.
- **MIDI clock in**: tick *k* plays pulse `k × ppqn / 24`. Pulses due between
  two ticks are spaced across the smoothed gap the master is keeping, so they
  do not burst out when the next tick arrives. The clock never passes the next
  tick's pulse until that tick comes, and each tick re-anchors the spacing.
  The tempo is estimated from 24 ticks a beat. At `ppqn=24` this is the old
  loop, one pulse per tick.
- **Ableton Link**: `sync(1 / wake_ppqn)`, one sync per cell, not one per
  pulse. If the opening bar falls between sync points, the first cell
  lasts only until the next sync point. Due pulses inside a cell are timed
  from Link's tempo.
- **Stall recovery**: a clock held up for more than a beat carries on from
  where it stopped instead of bursting. This threshold is counted in beats,
  not pulses.

## Rounding policy

Every rule below gives at 24 PPQN exactly the numbers it always did.

| What | Rule |
|---|---|
| Positions (`beat=`, steps, grids) | Truncate toward zero, treating anything within a millionth of a pulse of a whole number as that number |
| Durations | As positions, and never less than 1 pulse |
| Negative beats | Wrap within the cycle |
| Swing, groove, humanise | Python `round()` on the moved pulse |
| Ramps and glides | Control-grid steps from the ramp's start; the endpoint is always sent |
| Tempo ramps | One step per control step, the first on the ramp's first pulse |
| Live quantise | The next multiple of the quantum |
| Export | Each event's *absolute* pulse goes to an absolute tick, half rounding up, before any delta is taken. Rounding therefore never accumulates along a track. |

When a file is written coarser than it was played, a note that would start
and end on the same tick ends one tick later. A repeated note on the same
channel and device waits for that release. Several rapid repetitions can
therefore extend past their rounded positions. A stable sort keeps the
release before the next attack on a shared tick. All tracks end together
at the later of the playback stop and the last exported event.

## Migration

- **A piece that must sound and export exactly as before**: pass `ppqn=24`.
  With `export_ppqn=480` as well, the `.mid` file is byte-identical to one
  written before this change. Tested on the shared test piece.
- **Code that counts pulses itself** (`Pattern.add_note(position=...)`,
  `duration=` in pulses, `Sequencer` driven directly): a pulse is now
  1/960 beat. Either read `pattern.pulses_per_beat` / `composition.ppqn`, or
  make the piece with `ppqn=24`. `subsequence.constants.MIDI_QUARTER_NOTE` and
  its siblings stay at 24. They are MIDI clock's rate and the legacy
  resolution, and the engine no longer reads them.
- **A hand-built `Pattern` scheduled on a `Sequencer`** must count the same
  pulses to the beat. A mismatch raises a `ValueError` that names both rates.
- **Ramp `resolution=`** now counts control steps, not pulses. At the
  default `control_ppqn=24` that is the same twenty-fourth of a beat it always
  was, so existing ramps send the same messages at the same beats.
- **Files are written at 960 ticks to the beat by default**, where they used
  to be 480. Any reader that hard-codes 480 or 20 ticks a pulse should read
  `MidiFile.ticks_per_beat`, or the piece can pass `export_ppqn=480`.
- **`_advance_pulse()`** (private) still plays exactly one pulse, so code that
  patched it keeps working. The clock loops now call it only on due pulses.

## Determinism

- `ppqn=24` reproduces the old engine event for event.
  `tests/data/resolution_golden_24ppqn.json` was captured before the change,
  and `tests/test_resolution_determinism.py` compares against it.
- No new random draws were added. At every resolution, the shared piece's bass
  and keys send the same pitches, velocities, controller values and bends as
  at 24. Only their timing is finer.
- **Known exception**: `randomize(timing=...)` draws once per pulse that holds
  notes. Two notes that share a pulse at one resolution and not at another
  change how many draws it makes, so that part's later random choices differ
  between those resolutions. This is how it has always counted. Changing it
  would break the bit-for-bit reproduction at 24. 960 and 1920 agree on the
  test piece, because nothing in it shares a pulse at either.
- A render at a given resolution and seed is reproducible run to run.

## Benchmarks

Measured on an Intel Core i5-10210U (4 cores, 1.6 GHz), Linux 7.0, Python
3.13. "Before" is the commit this work started from (`c614221`), run from a
separate worktree with the same script. Results are medians of 5 runs, and
run-to-run spread is about 10%. Reproduce them with:

```
uv run python benchmarks/resolution.py --runs 5
PYTHONPATH=/path/to/old/checkout python benchmarks/resolution.py --runs 5
```

### Offline render (wall seconds; peak MiB allocated, from a separate traced run)

| Workload | Before | 24 | 96 | 480 | 960 | 1920 |
|---|---|---|---|---|---|---|
| sparse, 64 bars | 0.066 s | 0.018 s | 0.021 s | 0.018 s | 0.018 s | 0.018 s |
| dense, 32 bars | 0.234 s | 0.244 s | 0.311 s | 0.330 s | 0.338 s | 0.348 s |
| automation, 32 bars | 0.432 s | 0.563 s | 0.475 s | 0.486 s | 0.476 s | 0.477 s |
| rebuilds, 16 bars | 0.282 s | 0.283 s | 0.275 s | 0.273 s | 0.292 s | 0.274 s |
| groove + tempo ramp, 32 bars | 0.065 s | 0.063 s | 0.066 s | 0.064 s | 0.070 s | 0.068 s |
| long (dense), 256 bars | 1.941 s | 1.977 s | 2.356 s | 2.778 s | 2.830 s | 2.890 s |
| long: peak memory | 19.11 | 20.96 | 20.95 | 20.97 | 20.97 | 20.97 |
| long: scheduler points | 24 576 | 13 312 | 34 646 | 53 180 | 57 018 | 59 242 |
| long: pulses | 24 576 | 24 576 | 98 304 | 491 520 | 983 040 | 1 966 080 |

- The cost follows what is placed, not the pulse count. The sparse render
  passes 491 520 pulses at 1920 PPQN in 512 points, 3.7 times faster than the
  old per-pulse loop at 24.
- Dense, humanised material costs more at a high resolution, because notes
  that shared a pulse at 24 separate. The long render goes from 13 312 points
  at 24 to 57 018 at 960, and takes 1.46× the old time.
- Peak memory is the same at every resolution. It is 1.9 MiB above the old
  engine on the long render; the export accounts for most of that.
- Output event counts are identical at every resolution: 69 602 events on the
  long render, and the same message counts for automation.

### Real-time clock (idle, 8 bars at 120 BPM, virtual "Midi Through" port)

Two to three runs each:

| | Wakes per beat | CPU | P99 lateness | Max lateness | Late over 1 ms |
|---|---|---|---|---|---|
| Before | 24.00 | 0.85 s | 0.014 to 0.017 ms | 0.036 to 1.08 ms | 0 |
| 24 PPQN | 24.00 | 0.86 s | 0.027 to 0.044 ms | 0.31 to 1.30 ms | 0 |
| 960 PPQN | 24.00 | 0.85 s | 0.030 to 0.080 ms | 0.06 to 1.22 ms | 0 |

At 960 the clock wakes no more often and uses no more CPU than at 24. The
wakeable sleep adds a few tens of microseconds at P99. Single maxima around
1 ms appeared in the old engine too, and vary from run to run.

**What was not measured**: physical DIN MIDI or USB hardware, which this
machine does not have, and real-time following of an external clock or Link
session. These are covered by simulated tests
(`tests/test_external_clock_interpolation.py`,
`tests/test_link_clock_timing.py`), not by measurement. The finer resolution
is resolution, not accuracy: a note placed to 1/960 of a beat is sent within
the clock's lateness above, plus whatever the OS MIDI stack and the hardware
add.

## Limitations and risks

- `randomize(timing=...)` decisions can differ between resolutions (see
  Determinism).
- In real time, `pulse_count` trails the wall clock by up to one wake
  interval between due points: 1/24 beat at the default `wake_ppqn`.
- The time signature is still fixed for the whole piece, as before.
- A third-party subclass that overrides `Sequencer` loop internals
  (`_run_loop_*`, `_advance_pulse` timing) relies on private behaviour that
  changed.
- External clock interpolation assumes the master's tempo holds steady across
  one tick. A sudden tempo jump is corrected at the next tick, not within it.

## Files

New:
- `subsequence/timebase.py`
- `benchmarks/resolution.py`
- `docs/high-resolution-timing.md`
- `tests/test_timebase.py`
- `tests/test_resolution_threading.py`
- `tests/test_high_resolution_render.py`
- `tests/test_event_driven_clock.py`
- `tests/test_external_clock_interpolation.py`
- `tests/test_control_rate.py`
- `tests/test_resolution_determinism.py`
- `tests/test_live_editing_at_960.py`
- `tests/resolution_piece.py`
- `tests/data/resolution_golden_24ppqn.json`

Changed:
- `subsequence/sequencer.py`: the clock loops, the due-pulse scheduler,
  wake-ups, export, clock in and out, and Link
- `subsequence/composition.py`: the rate arguments, `ppqn`, and how patterns
  are made
- `subsequence/pattern.py`, `pattern_builder.py`, `pattern_algorithmic.py`,
  `pattern_midi.py`: the resolution is passed to every conversion; ramps step
  on the control grid
- `subsequence/groove.py`, `metre.py`, `motifs.py`, `display.py`,
  `link_clock.py`, `constants/`
- `subsequence/plugins/sequencers/engine.py`
- `benchmarks/clock_jitter.py`: `--ppqn`, wakes per beat, CPU time, late count
- `api-cheatsheet.md`: regenerated
- About 50 existing tests: pinned to `ppqn=24` where they assert 24-PPQN
  numbers, or made to read the resolution
