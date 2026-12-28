"""Didactic example 09 - su.scale_clamp, su.clamp, and su.flip range utilities.

Focuses on three numerical range-mapping utilities in
``subsequence.sequence_utils``:

- ``scale_clamp(value, in_min, in_max, out_min=0.0, out_max=1.0)``: Linearly
  maps ``value`` from ``[in_min, in_max]`` to ``[out_min, out_max]`` and clamps
  to the output bounds. Supports inverted ranges (``out_min > out_max``).
- ``clamp(value, low=0.0, high=1.0)``: Bounds a scalar or list to
  ``[low, high]``.
- ``flip(value, low=0.0, high=1.0)``: Reflects a scalar or list about the
  midpoint ``(low + high) / 2`` (``low + high - value``). Note that ``flip``
  does **NOT** clamp out-of-range inputs (e.g. ``flip(1.5, 0.0, 1.0) == -0.5``).

Renders 16 bars to ``09_su_scale_clamp.mid``.
"""

import pathlib

import subsequence
from subsequence import sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

SCALE_CHANNEL = 1
FLIP_CHANNEL = 2

INPUTS = [-0.5, 0.0, 0.5, 1.0, 1.5]

# 1. Rising and falling scale_clamp into MIDI velocity range 40..110.
rising_vels = [round(su.scale_clamp(v, 0.0, 1.0, 40.0, 110.0)) for v in INPUTS]
falling_vels = [round(su.scale_clamp(v, 0.0, 1.0, 110.0, 40.0)) for v in INPUTS]
assert rising_vels == [40, 40, 75, 110, 110]
assert falling_vels == [110, 110, 75, 40, 40]

# 2. clamp clips both extremes into [0.0, 1.0].
clamped = [su.clamp(v, 0.0, 1.0) for v in INPUTS]
assert clamped == [0.0, 0.0, 0.5, 1.0, 1.0]

# 3. flip reflects about midpoint without clamping.
flipped = [su.flip(v, 0.0, 1.0) for v in INPUTS]
assert flipped == [1.5, 1.0, 0.5, 0.0, -0.5]
assert su.flip(1.5, 0.0, 1.0) == -0.5
# Exact involution.
for v in INPUTS:
	assert su.flip(su.flip(v, 0.0, 1.0), 0.0, 1.0) == v

BASE_SCALE = [60, 62, 64, 67, 69]
composition = subsequence.Composition(bpm=108, key="C", scale="major_pentatonic", seed=42)


@composition.pattern(channel=SCALE_CHANNEL, beats=4)
def mapped_dynamics (p: subsequence.PatternBuilder) -> None:

	"""Drive velocity with rising (bars 1-8) and falling (bars 9-16) scale_clamp."""

	vels = rising_vels if p.cycle < 8 else falling_vels
	spacing = 4.0 / len(INPUTS)
	for i, (pitch, vel) in enumerate(zip(BASE_SCALE, vels)):
		p.note(pitch, beat=i * spacing, duration=spacing * 0.8, velocity=vel)


@composition.pattern(channel=FLIP_CHANNEL, beats=4)
def flipped_contour (p: subsequence.PatternBuilder) -> None:

	"""Map clamped vs flipped values into a soft accompaniment pitch contour."""

	vals = clamped if p.cycle % 2 == 0 else [su.clamp(v, 0.0, 1.0) for v in flipped]
	spacing = 4.0 / len(vals)
	for i, val in enumerate(vals):
		pitch = round(su.scale_clamp(val, 0.0, 1.0, 48.0, 60.0))
		p.note(pitch, beat=i * spacing, duration=spacing * 0.7, velocity=64)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
