"""Didactic example 13 - p.ghost_fill dynamic ghost notes around anchors.

Focuses on ``PatternBuilder.ghost_fill()`` around preplaced kick/snare anchors
on steps ``0, 4, 8, 12``:

- ``pitch``: Ghost note MIDI pitch.
- ``density``: Fill probability/density (``0.0`` produces zero ghosts vs
  ``0.35``).
- ``velocity``: Scalar ghost velocity (default ``35``).
- ``velocities``: Optional per-step list, tuple range, or callable that
  overrides ``velocity`` when supplied.
- ``bias``: Metric-position bias name (comparing ``"uniform"`` vs
  ``"offbeat"``).
- ``no_overlap``: Defaults to ``True`` in ``ghost_fill()`` (unlike
  ``euclidean``/``bresenham``), preserving preplaced anchors.
- ``grid``, ``duration``, ``seed``, ``rng``: Fixed 16-step grid and seed.

Renders 16 bars to ``13_p_ghost_fill.mid``.
"""

import pathlib
import random

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

KICK = 36
SNARE = 38
GRID = 16
SEED = 42

composition = subsequence.Composition(bpm=112, key="C", scale="minor", seed=SEED)

# Verify density=0.0 produces zero ghosts around anchors.
_pat_zero = subsequence.pattern.Pattern(channel=9, length=4)
_zero = subsequence.PatternBuilder(_pat_zero, cycle=0, default_grid=GRID, rng=random.Random(SEED))
_zero.hit_steps(KICK, [0, 8], velocity=115, duration=0.12)
_zero.hit_steps(SNARE, [4, 12], velocity=110, duration=0.12)
_before = sum(len(step.notes) for step in _pat_zero.steps.values())
_zero.ghost_fill(SNARE, density=0.0, velocity=32, bias="uniform", no_overlap=True, grid=GRID, seed=SEED)
assert sum(len(step.notes) for step in _pat_zero.steps.values()) == _before

# Verify no_overlap=True preserves anchor steps 4 and 12 for SNARE.
_pat_protected = subsequence.pattern.Pattern(channel=9, length=4)
_protected = subsequence.PatternBuilder(_pat_protected, cycle=0, default_grid=GRID, rng=random.Random(SEED))
_protected.hit_steps(SNARE, [4, 12], velocity=110, duration=0.12)
_protected.ghost_fill(SNARE, density=1.0, velocity=32, bias="uniform", no_overlap=True, grid=GRID, seed=SEED)
for _anchor in (4, 12):
	_pulse = _anchor * _pat_protected.pulses_per_beat // (GRID // 4)
	assert len(_pat_protected.steps[_pulse].notes) == 1


@composition.pattern(channel=10, beats=4)
def ghost_fill_study (p: subsequence.PatternBuilder) -> None:

	"""Compare density=0 vs 0.35, uniform vs offbeat bias, velocities, and no_overlap."""

	phase = p.cycle % 4
	p.hit_steps(KICK, [0, 8], velocity=116, duration=0.12)
	p.hit_steps(SNARE, [4, 12], velocity=112, duration=0.12)

	if phase == 0:
		# density=0.0: anchors only, zero ghost notes.
		p.ghost_fill(SNARE, density=0.0, velocity=32, bias="uniform", no_overlap=True, grid=GRID, duration=0.08, seed=SEED)

	elif phase == 1:
		# density=0.35, bias="uniform", scalar velocity=32, no_overlap=True.
		p.ghost_fill(SNARE, density=0.35, velocity=32, bias="uniform", no_overlap=True, grid=GRID, duration=0.08, seed=SEED)

	elif phase == 2:
		# density=0.35, bias="offbeat", per-step velocities list overriding velocity.
		per_step = [28, 34, 42, 30] * 4
		p.ghost_fill(SNARE, density=0.35, velocity=32, velocities=per_step, bias="offbeat", no_overlap=True, grid=GRID, duration=0.08, seed=SEED)

	else:
		# no_overlap=False with tuple velocity range.
		p.ghost_fill(SNARE, density=0.35, velocity=32, velocities=(26, 48), bias="offbeat", no_overlap=False, grid=GRID, duration=0.08, seed=SEED)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
