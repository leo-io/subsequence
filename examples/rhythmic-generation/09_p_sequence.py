"""Didactic example 09 - p.sequence polymetric parameter cycling.

Focuses on ``PatternBuilder.sequence()`` with independently cycling parameter
lists paired against 8 trigger steps:

- ``steps``: 0-based trigger step indices. Empty ``steps=[]`` is a clean no-op.
- ``pitches``: Single pitch or list that wraps/cycles when shorter than
  ``steps`` (3 pitches across 8 steps -> polymetric phasing).
- ``velocities``: Scalar, ``(low, high)`` tuple, or list (2 velocities cycling
  across 8 steps).
- ``velocity``: Optional alias/override for ``velocities`` when non-``None``.
- ``durations``: Scalar or list (4 durations cycling across 8 steps).
- ``grid``: Explicit grid override (comparing ``grid=16`` vs ``grid=8``).
- ``probability``: Per-step trigger probability (``1.0`` vs ``0.75``).
- ``seed`` and ``rng``: Fixed seed for reproducible probability rolls.

Note: Lists longer than ``steps`` are truncated with a warning (demonstrated
in phase 3).

Renders 16 bars to ``09_p_sequence.mid``.
"""

import pathlib
import random

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

STEPS_8 = [0, 2, 4, 5, 8, 10, 12, 14]
STEPS_GRID8 = [0, 1, 2, 3, 4, 5, 6, 7]
PITCHES_3 = [48, 55, 60]
VELOCITIES_2 = [104, 72]
DURATIONS_4 = [0.08, 0.16, 0.24, 0.4]
SEED = 42

composition = subsequence.Composition(bpm=118, key="C", scale="minor", seed=SEED)

# Empty steps=[] must be a clean no-op.
_pat_empty = subsequence.pattern.Pattern(channel=0, length=4)
_empty = subsequence.PatternBuilder(_pat_empty, cycle=0, default_grid=16, rng=random.Random(SEED))
_empty.sequence([], PITCHES_3, velocities=VELOCITIES_2, durations=DURATIONS_4, grid=16, seed=SEED)
assert len(_pat_empty.steps) == 0

# Verify velocity= works alone and passing both velocity= and velocities= raises ValueError.
_pat_override = subsequence.pattern.Pattern(channel=0, length=4)
_override = subsequence.PatternBuilder(_pat_override, cycle=0, default_grid=16, rng=random.Random(SEED))
_override.sequence(STEPS_8, PITCHES_3, velocity=95, durations=0.1, grid=16, seed=SEED)
assert all(n.velocity == 95 for step in _pat_override.steps.values() for n in step.notes)
try:
	_override.sequence(STEPS_8, PITCHES_3, velocities=VELOCITIES_2, velocity=95, durations=0.1, grid=16, seed=SEED)
	raise AssertionError("Expected ValueError when both velocity= and velocities= are passed")
except ValueError:
	pass


@composition.pattern(channel=1, beats=4)
def sequence_study (p: subsequence.PatternBuilder) -> None:

	"""Demonstrate polymetric list cycling, grid=16 vs 8, probability, and truncation."""

	phase = p.cycle % 4

	if phase == 0:
		# 3 pitches x 2 velocities x 4 durations across 8 steps on grid=16.
		p.sequence(STEPS_8, PITCHES_3, velocities=VELOCITIES_2, durations=DURATIONS_4, grid=16, probability=1.0, seed=SEED)

	elif phase == 1:
		# Same cycling lists on grid=8 (double-density placement).
		p.sequence(STEPS_GRID8, PITCHES_3, velocities=VELOCITIES_2, durations=DURATIONS_4, grid=8, probability=1.0, seed=SEED)

	elif phase == 2:
		# Seeded probability=0.75 on grid=16.
		p.sequence(STEPS_8, PITCHES_3, velocities=VELOCITIES_2, durations=DURATIONS_4, grid=16, probability=0.75, seed=SEED)

	else:
		# Over-long pitch list (> 8 items) demonstrates truncation warning.
		long_pitches = [48, 50, 52, 53, 55, 57, 59, 60, 62, 64]
		p.sequence(STEPS_8, long_pitches, velocities=VELOCITIES_2, durations=DURATIONS_4, grid=16, probability=1.0, seed=SEED)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
