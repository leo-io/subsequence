"""Didactic example 02 - su.density_warp log-odds density knob.

Focuses exclusively on ``subsequence.sequence_utils.density_warp()`` and both
of its parameters:

- ``value``: A probability/density float in ``[0, 1]`` or a per-step list of
  floats in ``[0, 1]``.
- ``amount``: The warp knob in ``[0, 1]`` - ``0.5`` is the exact identity,
  values below ``0.5`` thin (sparser), and values above ``0.5`` thicken (denser).

Log-odds additive map: ``W = (v * a) / (v * a + (1 - v) * (1 - a))``.
Saturates any ``0 < v < 1`` to ``0.0`` when ``amount=0.0`` and to ``1.0`` when
``amount=1.0``.

Renders 16 bars to ``02_su_density_warp.mid``.
"""

import pathlib
import random

import subsequence

su = subsequence.sequence_utils

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

SCALAR_CHANNEL = 10
LIST_CHANNEL = 1

SEED = 303
SCALAR_VALUE = 0.5
RISING_LIST = [0.1, 0.3, 0.5, 0.7, 0.9]
AMOUNTS = [0.25, 0.5, 0.75]

# Verify algebraic properties on scalar and list inputs.
assert su.density_warp(SCALAR_VALUE, 0.5) == SCALAR_VALUE
assert su.density_warp(RISING_LIST, 0.5) == RISING_LIST
assert su.density_warp(SCALAR_VALUE, 0.0) == 0.0
assert su.density_warp(SCALAR_VALUE, 1.0) == 1.0
assert su.density_warp(RISING_LIST, 0.0) == [0.0] * len(RISING_LIST)
assert su.density_warp(RISING_LIST, 1.0) == [1.0] * len(RISING_LIST)

for amount in AMOUNTS:
	warped_scalar = su.density_warp(SCALAR_VALUE, amount)
	warped_list = su.density_warp(RISING_LIST, amount)
	assert 0.0 <= warped_scalar <= 1.0
	assert all(0.0 <= w <= 1.0 for w in warped_list)
	print(f"amount={amount:.2f} scalar={warped_scalar:.4f} list={[round(w, 4) for w in warped_list]}")

# Check monotonicity across the rising list and formula accuracy.
sparse_list = su.density_warp(RISING_LIST, 0.25)
dense_list = su.density_warp(RISING_LIST, 0.75)
for v, ws, wd in zip(RISING_LIST, sparse_list, dense_list):
	assert ws < v < wd
	expected_dense = (v * 0.75) / (v * 0.75 + (1.0 - v) * 0.25)
	assert abs(wd - expected_dense) < 1e-12

composition = subsequence.Composition(bpm=116, key="D", scale="dorian", seed=42)


@composition.pattern(channel=SCALAR_CHANNEL, beats=4)
def scalar_warp_part (p: subsequence.PatternBuilder) -> None:

	"""Compare scalar 0.5 warped at amount=0.25, 0.5, 0.75, and 1.0."""

	schedule = [0.25, 0.5, 0.75, 1.0]
	amount = schedule[p.cycle % len(schedule)]
	warped = su.density_warp(SCALAR_VALUE, amount)
	steps = su.density_to_steps(warped, random.Random(SEED), length=16)

	if steps:
		p.sequence(steps=steps, pitches=42, velocities=80)


@composition.pattern(channel=LIST_CHANNEL, beats=4)
def list_warp_part (p: subsequence.PatternBuilder) -> None:

	"""Compare the rising list warped at 0.25 (sparser), 0.5 (identity), and 0.75 (denser)."""

	amount = AMOUNTS[p.cycle % len(AMOUNTS)]
	warped = su.density_warp(RISING_LIST * 3 + [0.5], amount)
	steps = su.density_to_steps(warped, random.Random(SEED + 1))

	if steps:
		p.sequence(steps=steps, pitches=62, velocities=84)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
