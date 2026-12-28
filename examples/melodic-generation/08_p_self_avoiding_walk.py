"""Didactic example 08 - p.self_avoiding_walk step-wise non-repeating lines.

Focuses exclusively on ``PatternBuilder.self_avoiding_walk()`` and all of its
parameters and cross-cycle behaviours:

- ``pitches``: Ordered sequence of pitches. Demonstrated with:
  1. A fixed scale list from ``subsequence.scale_notes()``: cycle 0 begins at
     the middle index, and every subsequent cycle resumes from the exact index
     the previous cycle ended on while remembering up to ``len(pitches)``
     recent choices so pitches do not immediately trill or repeat.
  2. A dynamic chord-tracking pitch pool that changes across bars: when the
     pool changes, the walk resumes from the pitch in the new pool nearest the
     previous bar's final pitch (preferring the lower pitch on ties) while
     retaining overlap memory.
- ``spacing``: Beat spacing between steps (``0.25`` sixteenths, ``0.5`` eighths,
  ``1.0`` quarters).
- ``velocity``: Fixed ``int`` velocity and ``(low, high)`` per-note range tuple.
- ``duration``: Short detached gate (``0.16``) vs connected gate (``0.85``).
- ``seed`` and ``rng``: Per-call ``seed=`` fixes that bar's random draws
  **relative to the incoming cross-bar walk position and memory** (it does not
  reset the walk's position), contrasted with a persistent ``random.Random``.

Renders 16 bars to ``08_p_self_avoiding_walk.mid``.
"""

import pathlib
import random

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

SCALE_WALK_CHANNEL = 1
CHORD_WALK_CHANNEL = 2

composition = subsequence.Composition(bpm=120, key="E", scale="aeolian", seed=77)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.35)

# Ordered 10-note E aeolian pitch ladder (E4 to G5).
LEAD_LADDER = subsequence.scale_notes("E", "aeolian", low=64, high=79)
chord_walk_rng = random.Random(314)


@composition.pattern(channel=SCALE_WALK_CHANNEL, beats=4)
def continuous_scale_walk (p: subsequence.PatternBuilder) -> None:

	"""Walk a fixed scale pool across bars while varying spacing, velocity, and duration."""

	if p.cycle % 4 < 2:
		# Fast sixteenth-note walk with randomised velocity tuple and crisp gate.
		p.self_avoiding_walk(
			pitches=LEAD_LADDER,
			spacing=0.25,
			velocity=(64, 102),
			duration=0.16,
		)

	elif p.cycle % 4 == 2:
		# Eighth-note walk with fixed scalar velocity and longer gate; resumes from
		# the exact note index the sixteenth-note bar ended on.
		p.self_avoiding_walk(
			pitches=LEAD_LADDER,
			spacing=0.5,
			velocity=88,
			duration=0.44,
		)

	else:
		# Quarter-note walk: seed=12 fixes this bar's RNG rolls given the incoming
		# cross-bar position and memory (not a reset to identical absolute pitches).
		p.self_avoiding_walk(
			pitches=LEAD_LADDER,
			spacing=1.0,
			velocity=92,
			duration=0.85,
			seed=12,
		)


@composition.pattern(channel=CHORD_WALK_CHANNEL, beats=4)
def dynamic_chord_walk (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Walk a chord-derived pool that changes each bar, resuming from nearest pitch."""

	dynamic_pool = sorted(set(chord.tones(root=48, count=6)))

	p.self_avoiding_walk(
		pitches=dynamic_pool,
		spacing=0.5,
		velocity=(70, 92),
		duration=0.42,
		rng=chord_walk_rng,
	)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
