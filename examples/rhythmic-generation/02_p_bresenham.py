"""Didactic example 02 - p.bresenham line-drawing pulse distribution.

Mirrors ``01_p_euclidean.py`` on a fixed 16-step grid using
``PatternBuilder.bresenham()`` and compares onset indices directly against
``euclidean()``:

- ``pitch``: Drum MIDI note (kick ``36``, snare ``38``, hi-hat ``42``).
- ``pulses``: Number of pulses distributed evenly via Bresenham's algorithm
  (``3``, ``5``, and ``8`` on ``grid=16``).
- ``velocity``: Fixed ``int`` velocity (default ``100``).
- ``duration``: Gate length in beats (default ``0.1``).
- ``probability``: Per-step trigger probability (``1.0`` vs ``0.6`` under a
  fixed ``seed``).
- ``no_overlap``: When ``True``, skips steps where the same pitch already
  exists (tested against preplaced anchors on steps ``0`` and ``4``).
- ``seed`` and ``rng``: Fixed seed for reproducible probability rolls.

Renders 16 bars to ``02_p_bresenham.mid``.
"""

import pathlib
import random

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

KICK = 36
SNARE = 38
HAT = 42
GRID = 16
SEED = 42

composition = subsequence.Composition(bpm=118, key="C", scale="minor", seed=SEED)


def _compare_pair (pulses: int) -> tuple[list[int], list[int]]:

	"""Return (euclidean_steps, bresenham_steps) for identical grid and pulses."""

	pat_euc = subsequence.pattern.Pattern(channel=9, length=4)
	p_euc = subsequence.PatternBuilder(pat_euc, cycle=0, default_grid=GRID, rng=random.Random(SEED))
	p_euc.euclidean(KICK, pulses=pulses, velocity=100, duration=0.1, seed=SEED)
	euc_steps = [int(round((pulse / pat_euc.pulses_per_beat) * GRID / 4.0)) for pulse in sorted(pat_euc.steps)]

	pat_bre = subsequence.pattern.Pattern(channel=9, length=4)
	p_bre = subsequence.PatternBuilder(pat_bre, cycle=0, default_grid=GRID, rng=random.Random(SEED))
	p_bre.bresenham(KICK, pulses=pulses, velocity=100, duration=0.1, seed=SEED)
	bre_steps = [int(round((pulse / pat_bre.pulses_per_beat) * GRID / 4.0)) for pulse in sorted(pat_bre.steps)]

	return euc_steps, bre_steps


for _pulses in (3, 5, 8):
	_euc, _bre = _compare_pair(_pulses)
	assert len(_euc) == _pulses and len(_bre) == _pulses
	print(f"pulses={_pulses}: euclidean={_euc} bresenham={_bre}")

# Verify no_overlap=True skips preplaced anchor step 0.
_pat_probe = subsequence.pattern.Pattern(channel=9, length=4)
_probe = subsequence.PatternBuilder(_pat_probe, cycle=0, default_grid=GRID, rng=random.Random(SEED))
_probe.hit_steps(KICK, [0], velocity=115, duration=0.1)
_probe.bresenham(KICK, pulses=5, velocity=100, duration=0.1, no_overlap=True, seed=SEED)
assert len(_pat_probe.steps[0].notes) == 1


@composition.pattern(channel=10, beats=4)
def bresenham_study (p: subsequence.PatternBuilder) -> None:

	"""Mirror euclidean pulses=3/5/8 with probability=0.6 and no_overlap=True."""

	phase = p.cycle % 4
	p.hit_steps(KICK, [0, 4], velocity=118, duration=0.1)

	if phase == 0:
		p.bresenham(KICK, pulses=3, velocity=100, duration=0.1, probability=1.0, no_overlap=False, seed=SEED)
		p.bresenham(HAT, pulses=8, velocity=72, duration=0.08, probability=1.0, no_overlap=False, seed=SEED)

	elif phase == 1:
		p.bresenham(KICK, pulses=5, velocity=100, duration=0.1, probability=1.0, no_overlap=False, seed=SEED)
		p.bresenham(SNARE, pulses=3, velocity=88, duration=0.1, probability=1.0, no_overlap=False, seed=SEED)

	elif phase == 2:
		p.bresenham(KICK, pulses=8, velocity=96, duration=0.1, probability=0.6, no_overlap=False, seed=SEED)
		p.bresenham(HAT, pulses=8, velocity=74, duration=0.08, probability=0.6, no_overlap=False, seed=SEED)

	else:
		p.bresenham(KICK, pulses=5, velocity=100, duration=0.1, probability=1.0, no_overlap=True, seed=SEED)
		p.bresenham(SNARE, pulses=5, velocity=88, duration=0.1, probability=1.0, no_overlap=False, seed=SEED)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
