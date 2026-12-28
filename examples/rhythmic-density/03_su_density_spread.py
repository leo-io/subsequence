"""Didactic example 03 - su.density_spread log-odds contrast control.

Focuses exclusively on ``subsequence.sequence_utils.density_spread()`` and
every one of its parameters:

- ``value``: A probability/density float in ``[0, 1]`` or a per-step list of
  floats in ``[0, 1]``.
- ``amount``: The spread knob in ``[0, 1]`` - ``0.5`` is the exact identity,
  ``0.25`` contracts contrast (gain ``k = 1/3``), and ``0.75`` expands contrast
  (gain ``k = 3``).
- ``midpoint``: Fixed anchor in the open interval ``(0, 1)`` (default ``0.5``).
  Values equal to ``midpoint`` never move.

Follows ``odds(out) = odds(v)**k * odds(mid)**(1 - k)`` where
``k = amount / (1 - amount)``, so ``amount`` and ``1 - amount`` are exact
inverses.

Renders 16 bars to ``03_su_density_spread.mid``.
"""

import pathlib
import random

import subsequence

su = subsequence.sequence_utils

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

DEFAULT_MID_CHANNEL = 1
SHIFTED_MID_CHANNEL = 2

SEED = 404
VALUES = [0.2, 0.5, 0.8]
AMOUNTS = [0.25, 0.5, 0.75]

# Verify fixed-point invariance at midpoint and exact inverse pairing.
for mid in (0.5, 0.25):
	assert su.density_spread(mid, 0.25, midpoint=mid) == mid
	assert su.density_spread(mid, 0.75, midpoint=mid) == mid

contracted = su.density_spread(VALUES, 0.25, midpoint=0.5)
identity = su.density_spread(VALUES, 0.5, midpoint=0.5)
expanded = su.density_spread(VALUES, 0.75, midpoint=0.5)
round_trip = su.density_spread(contracted, 0.75, midpoint=0.5)
shifted = su.density_spread(VALUES, 0.75, midpoint=0.25)

assert identity == VALUES
assert contracted[1] == 0.5
assert expanded[1] == 0.5
assert contracted[0] > VALUES[0] and contracted[2] < VALUES[2]
assert expanded[0] < VALUES[0] and expanded[2] > VALUES[2]
assert all(abs(a - b) < 1e-12 for a, b in zip(round_trip, VALUES))
assert shifted[0] < VALUES[0] and shifted[1] > VALUES[1] and shifted[2] > VALUES[2]

print(f"input               -> {VALUES}")
print(f"contract (0.25, .5) -> {[round(v, 4) for v in contracted]}")
print(f"identity (0.50, .5) -> {[round(v, 4) for v in identity]}")
print(f"expand   (0.75, .5) -> {[round(v, 4) for v in expanded]}")
print(f"expand   (0.75, .25)-> {[round(v, 4) for v in shifted]}")

composition = subsequence.Composition(bpm=112, key="F", scale="major", seed=42)


@composition.pattern(channel=DEFAULT_MID_CHANNEL, beats=4)
def default_midpoint_part (p: subsequence.PatternBuilder) -> None:

	"""Cycle contraction (0.25), identity (0.5), and expansion (0.75) about midpoint=0.5."""

	amount = AMOUNTS[p.cycle % len(AMOUNTS)]
	spread = su.density_spread(VALUES * 5 + [0.5], amount, midpoint=0.5)
	steps = su.density_to_steps(spread, random.Random(SEED))

	if steps:
		velocities = [52 + int(spread[i] * 56) for i in steps]
		p.sequence(steps=steps, pitches=65, velocities=velocities)


@composition.pattern(channel=SHIFTED_MID_CHANNEL, beats=4)
def shifted_midpoint_part (p: subsequence.PatternBuilder) -> None:

	"""Keep amount=0.75 and identical input while pivoting around midpoint=0.25."""

	spread = su.density_spread(VALUES * 5 + [0.25], 0.75, midpoint=0.25)
	steps = su.density_to_steps(spread, random.Random(SEED + 1))

	if steps:
		velocities = [52 + int(spread[i] * 56) for i in steps]
		p.sequence(steps=steps, pitches=72, velocities=velocities)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
