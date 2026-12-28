"""Didactic example 03 - p.bresenham_poly interlocking multi-voice rhythms.

Focuses on ``PatternBuilder.bresenham_poly()`` and all of its parameters:

- ``parts``: Mapping of ``pitch -> weight``. Weights summing ``< 1.0`` leave
  evenly spaced rests; weights summing ``> 1.0`` are scaled proportionally so
  no voice is starved. Each step is assigned to at most one voice.
- ``velocity``: Scalar ``int`` or per-part ``dict`` mapping each voice to its
  own velocity.
- ``duration``: Gate length in beats (default ``0.1``).
- ``grid``: Explicit grid override (contrasting ``grid=12`` vs ``grid=16``).
- ``probability``: Per-step trigger probability (``1.0`` vs ``0.75``).
- ``no_overlap``: When ``True``, protects preplaced anchors from being
  overwritten.
- ``seed`` and ``rng``: Fixed seed for reproducible probability rolls.

Renders 16 bars to ``03_p_bresenham_poly.mid``.
"""

import pathlib
import random

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

KICK = 36
SNARE = 38
HAT = 42
SEED = 42

composition = subsequence.Composition(bpm=120, key="C", scale="minor", seed=SEED)

# Verify mutually exclusive step assignment for weights summing < 1.0 and > 1.0.
_pat_sparse = subsequence.pattern.Pattern(channel=9, length=4)
_sparse = subsequence.PatternBuilder(_pat_sparse, cycle=0, default_grid=16, rng=random.Random(SEED))
_sparse.bresenham_poly({KICK: 0.25, SNARE: 0.25}, velocity=100, duration=0.1, grid=16, seed=SEED)
_sparse_steps = [int(round((pulse / _pat_sparse.pulses_per_beat) * 4.0)) for pulse in _pat_sparse.steps]
assert len(_sparse_steps) == len(set(_sparse_steps))
assert len(_sparse_steps) < 16

_pat_dense = subsequence.pattern.Pattern(channel=9, length=4)
_dense = subsequence.PatternBuilder(_pat_dense, cycle=0, default_grid=16, rng=random.Random(SEED))
_dense.bresenham_poly({KICK: 0.6, SNARE: 0.6, HAT: 0.4}, velocity={KICK: 112, SNARE: 92, HAT: 70}, duration=0.1, grid=16, seed=SEED)
_dense_steps = [int(round((pulse / _pat_dense.pulses_per_beat) * 4.0)) for pulse in _pat_dense.steps]
assert len(_dense_steps) == len(set(_dense_steps))
assert {n.pitch for step in _pat_dense.steps.values() for n in step.notes} == {KICK, SNARE, HAT}


@composition.pattern(channel=10, beats=4)
def bresenham_poly_study (p: subsequence.PatternBuilder) -> None:

	"""Compare sparse <1.0 weights, scaled >1.0 weights, grid=12 vs 16, and no_overlap."""

	phase = p.cycle % 4

	if phase == 0:
		# 2-voice weights summing to 0.5 (< 1.0): leaves 50% rests.
		p.bresenham_poly({KICK: 0.25, SNARE: 0.25}, velocity=100, duration=0.1, grid=16, seed=SEED)

	elif phase == 1:
		# 3-voice weights summing to 1.6 (> 1.0): proportionally scaled, per-part velocity dict.
		p.bresenham_poly(
			{KICK: 0.6, SNARE: 0.6, HAT: 0.4},
			velocity={KICK: 114, SNARE: 94, HAT: 72},
			duration=0.1,
			grid=16,
			seed=SEED,
		)

	elif phase == 2:
		# grid=12 triplet feel with probability=0.75.
		p.bresenham_poly(
			{KICK: 0.4, SNARE: 0.3, HAT: 0.5},
			velocity={KICK: 110, SNARE: 90, HAT: 68},
			duration=0.1,
			grid=12,
			probability=0.75,
			seed=SEED,
		)

	else:
		# no_overlap=True protecting a preplaced anchor on step 0.
		p.hit_steps(KICK, [0], velocity=120, duration=0.12)
		p.bresenham_poly(
			{KICK: 0.5, SNARE: 0.5, HAT: 0.4},
			velocity={KICK: 108, SNARE: 88, HAT: 68},
			duration=0.1,
			grid=16,
			probability=1.0,
			no_overlap=True,
			seed=SEED,
		)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
