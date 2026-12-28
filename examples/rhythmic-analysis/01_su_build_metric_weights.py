"""Didactic example 01 - su.build_metric_weights hierarchical metric weights.

Focuses on ``subsequence.sequence_utils.build_metric_weights()`` and its
parameters:

- ``time_signature``: ``(beats, unit)`` tuple selecting simple, compound, or
  irregular grouping:
  - Simple ``/4`` metres such as ``(4, 4)`` accent written beats, with the
    half-bar raised to ``0.75`` for even beat counts.
  - Compound metres such as ``(6, 8)`` group units in threes.
  - Irregular metres such as ``(7, 8)`` group ``2+2+3`` by default.
- ``grid``: Number of equal steps across one bar. Each step receives one of:
  - ``1.0`` on the downbeat (index ``0``).
  - ``0.75`` on the half-bar (when a group start lands at ``beats / 2``).
  - ``0.5`` on other beat/group starts.
  - ``0.25`` on half-beats (simple metres) or non-start written units (grouped
    metres).
  - ``0.125`` on finer subdivisions.

Renders 8 bars to ``01_su_build_metric_weights.mid`` (``split_channels=False``),
mapping each metric weight directly to MIDI velocity so the hierarchy is audible.
"""

import pathlib

import subsequence
from subsequence import sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

SIMPLE_CHANNEL = 1
COMPOUND_CHANNEL = 2
IRREGULAR_CHANNEL = 3

weights_4_4_16 = su.build_metric_weights((4, 4), grid=16)
weights_6_8_12 = su.build_metric_weights((6, 8), grid=12)
weights_7_8_7 = su.build_metric_weights((7, 8), grid=7)
weights_7_8_14 = su.build_metric_weights((7, 8), grid=14)

assert weights_4_4_16[0] == 1.0 and len(weights_4_4_16) == 16
assert weights_6_8_12[0] == 1.0 and len(weights_6_8_12) == 12
assert weights_7_8_7[0] == 1.0 and len(weights_7_8_7) == 7
assert weights_7_8_14[0] == 1.0 and len(weights_7_8_14) == 14

# Verify expected hierarchy values for (4, 4) at grid=16.
assert weights_4_4_16[0] == 1.0    # downbeat
assert weights_4_4_16[8] == 0.75   # half-bar (beat 3)
assert weights_4_4_16[4] == 0.5    # beat 2
assert weights_4_4_16[12] == 0.5   # beat 4
assert weights_4_4_16[2] == 0.25   # half-beat
assert weights_4_4_16[1] == 0.125  # sixteenth subdivision

# Verify compound (6, 8) groups in threes (starts at units 0 and 3).
assert weights_6_8_12[0] == 1.0
assert weights_6_8_12[6] == 0.75
assert weights_6_8_12[2] == 0.25
assert weights_6_8_12[1] == 0.125

# Verify irregular (7, 8) groups 2+2+3 (starts at units 0, 2, 4).
assert weights_7_8_7 == [1.0, 0.25, 0.5, 0.25, 0.5, 0.25, 0.25]
assert weights_7_8_14[0] == 1.0
assert weights_7_8_14[4] == 0.5
assert weights_7_8_14[8] == 0.5

print("(4, 4) grid=16:", weights_4_4_16)
print("(6, 8) grid=12:", weights_6_8_12)
print("(7, 8) grid=7 :", weights_7_8_7)
print("(7, 8) grid=14:", weights_7_8_14)

composition = subsequence.Composition(bpm=112, key="C", scale="ionian", seed=42)


def _weight_to_velocity (weight: float) -> int:

	"""Map a metric weight in [0.125, 1.0] to an audible MIDI velocity."""

	return int(44 + round(weight * 72))


@composition.pattern(channel=SIMPLE_CHANNEL, beats=4)
def simple_4_4_pattern (p: subsequence.PatternBuilder) -> None:

	"""Play all 16 subdivisions of (4, 4) accented by metric weight."""

	step = 4.0 / len(weights_4_4_16)
	for i, w in enumerate(weights_4_4_16):
		p.note(pitch=60, beat=i * step, velocity=_weight_to_velocity(w), duration=step * 0.75)


@composition.pattern(channel=COMPOUND_CHANNEL, beats=4)
def compound_6_8_pattern (p: subsequence.PatternBuilder) -> None:

	"""Play all 12 subdivisions of (6, 8) over the bar to contrast triple grouping."""

	step = 4.0 / len(weights_6_8_12)
	for i, w in enumerate(weights_6_8_12):
		p.note(pitch=67, beat=i * step, velocity=_weight_to_velocity(w), duration=step * 0.75)


@composition.pattern(channel=IRREGULAR_CHANNEL, beats=4)
def irregular_7_8_pattern (p: subsequence.PatternBuilder) -> None:

	"""Play (7, 8) at grid=14 on alternate bars to highlight 2+2+3 accents."""

	if p.cycle % 2 == 1:
		step = 4.0 / len(weights_7_8_14)
		for i, w in enumerate(weights_7_8_14):
			p.note(pitch=72, beat=i * step, velocity=_weight_to_velocity(w), duration=step * 0.7)


if __name__ == "__main__":

	composition.render(bars=8, filename=OUTPUT_MIDI, split_channels=False)
