"""Didactic example 11 - p.hit and p.hit_steps explicit placement.

Compares ``PatternBuilder.hit()`` (float beat positions) and
``PatternBuilder.hit_steps()`` (0-based grid indices):

- ``hit(pitch, beats, velocity=100, duration=0.1)``: Takes float beat
  positions inside the pattern; has no ``probability`` parameter.
- ``hit_steps(pitch, steps, velocity=100, duration=0.1, grid=None,
  probability=1.0, seed=None, rng=None)``: Takes 0-based grid indices and
  supports ``grid``, ``probability``, ``seed``, and ``rng``.

On a 4-beat bar with ``grid=16``, ``beats=[0.0, 1.5, 3.0]`` and
``steps=[0, 6, 12]`` produce identical onset positions.

Renders 16 bars to ``11_p_hit.mid``.
"""

import pathlib
import random

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

KICK = 36
SNARE = 38
GRID = 16
SEED = 42

composition = subsequence.Composition(bpm=120, key="C", scale="minor", seed=SEED)

# Assert identical pulse positions between hit(beats) and hit_steps(steps, grid=16).
_pat_hit = subsequence.pattern.Pattern(channel=9, length=4)
_p_hit = subsequence.PatternBuilder(_pat_hit, cycle=0, default_grid=GRID, rng=random.Random(SEED))
_p_hit.hit(KICK, [0.0, 1.5, 3.0], velocity=100, duration=0.1)

_pat_steps = subsequence.pattern.Pattern(channel=9, length=4)
_p_steps = subsequence.PatternBuilder(_pat_steps, cycle=0, default_grid=GRID, rng=random.Random(SEED))
_p_steps.hit_steps(KICK, [0, 6, 12], velocity=100, duration=0.1, grid=GRID)

assert sorted(_pat_hit.steps.keys()) == sorted(_pat_steps.steps.keys())


@composition.pattern(channel=10, beats=4)
def hit_study (p: subsequence.PatternBuilder) -> None:

	"""Contrast hit vs hit_steps, short vs long duration, and probability=1.0 vs 0.6."""

	phase = p.cycle % 4

	if phase == 0:
		# Float beat positions via p.hit, crisp duration=0.08.
		p.hit(KICK, [0.0, 1.5, 3.0], velocity=108, duration=0.08)

	elif phase == 1:
		# Equivalent 0-based grid indices via p.hit_steps, crisp duration=0.08.
		p.hit_steps(KICK, [0, 6, 12], velocity=108, duration=0.08, grid=GRID, probability=1.0)

	elif phase == 2:
		# Longer duration=0.45 on hit_steps.
		p.hit_steps(KICK, [0, 6, 12], velocity=104, duration=0.45, grid=GRID, probability=1.0)
		p.hit_steps(SNARE, [4, 12], velocity=86, duration=0.12, grid=GRID, probability=1.0)

	else:
		# Seeded probability=0.6 on hit_steps.
		p.hit_steps(KICK, [0, 6, 12], velocity=104, duration=0.15, grid=GRID, probability=1.0)
		p.hit_steps(SNARE, [2, 4, 6, 10, 12, 14], velocity=82, duration=0.1, grid=GRID, probability=0.6, seed=SEED)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
