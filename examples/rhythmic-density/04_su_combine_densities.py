"""Didactic example 04 - su.combine_densities multi-layer consensus.

Focuses exclusively on ``subsequence.sequence_utils.combine_densities()`` and
both of its parameters:

- ``layers``: Non-empty list of scalar floats or per-step float lists in
  ``[0, 1]``. Scalar layers broadcast across list lengths; shorter lists
  cycle; any empty list layer yields ``[]``.
- ``strategy``: Reducer name - ``"geomean"`` (default), ``"min"``, ``"mean"``,
  or ``"product"``.

Compares zero-step behaviour across all four strategies: ``"geomean"``,
``"min"``, and ``"product"`` collapse to ``0.0`` when any layer is ``0.0``,
while ``"mean"`` stays positive.

Renders 16 bars to ``04_su_combine_densities.mid``.
"""

import pathlib
import random

import subsequence

su = subsequence.sequence_utils

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

COMBINED_CHANNEL = 1
REFERENCE_CHANNEL = 10

SEED = 505
SCALAR_LAYER = 0.8
LAYER_A = [0.9, 0.5, 0.1, 0.0]
LAYER_B = [0.6, 0.6, 0.6, 0.6]
LAYERS = [SCALAR_LAYER, LAYER_A, LAYER_B]
STRATEGIES = ["geomean", "min", "mean", "product"]

results = {name: su.combine_densities(LAYERS, strategy=name) for name in STRATEGIES}

# Verify empty-list edge case and ordering inequalities at every step.
assert su.combine_densities([SCALAR_LAYER, []], strategy="geomean") == []

for name, values in results.items():
	assert len(values) == len(LAYER_A)
	print(f"strategy={name:<7s} -> {[round(v, 4) for v in values]}")

for i in range(len(LAYER_A)):
	v_prod = results["product"][i]
	v_min = results["min"][i]
	v_geo = results["geomean"][i]
	v_mean = results["mean"][i]
	assert 0.0 <= v_prod <= v_min <= v_geo <= v_mean <= 1.0

# Zero-step behaviour at index 3 (where LAYER_A[3] == 0.0).
assert results["geomean"][3] == 0.0
assert results["min"][3] == 0.0
assert results["product"][3] == 0.0
assert results["mean"][3] > 0.0

composition = subsequence.Composition(bpm=120, key="A", scale="minor", seed=42)


@composition.pattern(channel=COMBINED_CHANNEL, beats=4)
def combined_part (p: subsequence.PatternBuilder) -> None:

	"""Rotate through geomean, min, mean, and product every bar."""

	strategy = STRATEGIES[p.cycle % len(STRATEGIES)]
	consensus = results[strategy] * 4
	steps = su.density_to_steps(consensus, random.Random(SEED))

	if steps:
		velocities = [55 + int(consensus[i] * 50) for i in steps]
		p.sequence(steps=steps, pitches=69, velocities=velocities)


@composition.pattern(channel=REFERENCE_CHANNEL, beats=4)
def pulse_reference (p: subsequence.PatternBuilder) -> None:

	"""Steady quarter-note pulse so zero-step gaps are clearly audible."""

	p.sequence(steps=[0, 4, 8, 12], pitches=36, velocities=88)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
