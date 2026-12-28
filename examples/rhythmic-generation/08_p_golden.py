"""Didactic example 08 - p.golden irrational low-discrepancy placement.

Focuses on ``PatternBuilder.golden()`` which places events at sorted
irrational positions ``frac(i * phi) * bar_length``:

- ``pitches``: Single pitch or cycling pitch pool sequence. Swapping the pitch
  pool must never shift onset times.
- ``count``: Number of events placed inside the 4-beat bar (``5`` vs ``8``).
- ``velocity``: Fixed ``int`` or ``(low, high)`` uniform random tuple.
- ``duration``: Short crisp gate (``0.1``) vs longer overlapping gate (``0.45``).
- ``seed`` and ``rng``: Fixed seed for reproducible velocity draws.

Renders 16 bars to ``08_p_golden.mid``.
"""

import pathlib
import random

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

SINGLE_PITCH = 60
POOL_PITCHES = [60, 63, 67, 70]
SEED = 42

composition = subsequence.Composition(bpm=112, key="C", scale="minor", seed=SEED)

# Verify onset times are invariant when swapping single pitch for a cycling pitch pool.
_pat_single = subsequence.pattern.Pattern(channel=0, length=4)
_p_single = subsequence.PatternBuilder(_pat_single, cycle=0, rng=random.Random(SEED))
_p_single.golden(SINGLE_PITCH, count=8, velocity=80, duration=0.2, seed=SEED)

_pat_pool = subsequence.pattern.Pattern(channel=0, length=4)
_p_pool = subsequence.PatternBuilder(_pat_pool, cycle=0, rng=random.Random(SEED))
_p_pool.golden(POOL_PITCHES, count=8, velocity=80, duration=0.2, seed=SEED)

assert sorted(_pat_single.steps.keys()) == sorted(_pat_pool.steps.keys())
assert [n.pitch for pulse in sorted(_pat_pool.steps) for n in _pat_pool.steps[pulse].notes] == [POOL_PITCHES[i % len(POOL_PITCHES)] for i in range(8)]


@composition.pattern(channel=1, beats=4)
def golden_study (p: subsequence.PatternBuilder) -> None:

	"""Compare count=5 vs 8, single pitch vs pool, fixed vs tuple velocity, and duration."""

	phase = p.cycle % 4

	if phase == 0:
		# count=5, single pitch, fixed velocity, short duration=0.1.
		p.golden(SINGLE_PITCH, count=5, velocity=86, duration=0.1, seed=SEED)

	elif phase == 1:
		# count=8, single pitch, fixed velocity, duration=0.2.
		p.golden(SINGLE_PITCH, count=8, velocity=86, duration=0.2, seed=SEED)

	elif phase == 2:
		# count=8, cycling pitch pool, fixed velocity, duration=0.1.
		p.golden(POOL_PITCHES, count=8, velocity=86, duration=0.1, seed=SEED)

	else:
		# count=8, cycling pitch pool, (low, high) velocity tuple, duration=0.45.
		p.golden(POOL_PITCHES, count=8, velocity=(62, 108), duration=0.45, seed=SEED)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
