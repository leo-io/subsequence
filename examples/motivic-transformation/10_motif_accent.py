"""Didactic example 10 - Motif.accent and Motif.with_velocity dynamics.

Focuses on selective beat accentuation and global dynamic replacement:

- ``accent(beat: float, amount: int = 20)``: Adds ``amount`` velocity to every
  event within ``1e-9`` of ``beat`` (so simultaneous notes in a dyad are both
  updated), clamping both scalar and tuple bounds to ``[1, 127]``.
- ``with_velocity(velocity: int or Tuple[int, int] or List[int])``: Replaces
  every note's velocity globally across the motif.

Renders 16 bars to ``10_motif_accent.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

MOTIF_CHANNEL = 1

composition = subsequence.Composition(bpm=116, key="C", scale="major", seed=42)
composition.harmony(style="functional_major", cycle_beats=4, key_pull=0.25)

base = subsequence.Motif.degrees(
	[1, 3, 5, 4, 2],
	beats=[0.0, 1.0, 2.0, 3.0, 3.5],
	velocities=[80, 110, 20, 80, 76],
	durations=[0.8, 0.8, 0.8, 0.4, 0.4],
	length=4.0,
)
# Add a second simultaneous note at beat 1.0 to form a dyad.
dyad_note = subsequence.Motif.degrees([5], beats=[1.0], velocities=[84], durations=[0.8], length=4.0)
source = base & dyad_note
original_events = source.events

accented = source.accent(1.0, amount=25)
de_accented = source.accent(2.0, amount=-30)
flat_vel = source.with_velocity(92)
range_vel = source.with_velocity((60, 110))

assert source.events == original_events

# Both dyad notes at beat 1.0 were boosted and clamped to [1, 127].
beat1_events = [e for e in accented.events if abs(e.beat - 1.0) < 1e-9]
assert len(beat1_events) == 2
assert {e.velocity for e in beat1_events} == {127, 109}

# Beat 2.0 de-accent clamped at 1.
beat2_events = [e for e in de_accented.events if abs(e.beat - 2.0) < 1e-9]
assert beat2_events[0].velocity == 1

# with_velocity replaces every note globally.
assert all(e.velocity == 92 for e in flat_vel.events)
assert all(e.velocity == (60, 110) for e in range_vel.events)

variants = [accented, de_accented, flat_vel, range_vel]


@composition.pattern(channel=MOTIF_CHANNEL, beats=4)
def dynamic_line (p: subsequence.PatternBuilder) -> None:

	"""Cycle accented, de-accented, flat-velocity, and range-velocity variants."""

	p.motif(variants[p.cycle % len(variants)], root=60, fit=0.0)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
