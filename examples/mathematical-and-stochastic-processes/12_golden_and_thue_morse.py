"""Didactic example 12 - su.golden_rhythm and su.thue_morse.

Focuses exclusively on ``subsequence.sequence_utils.golden_rhythm()`` and
``subsequence.sequence_utils.thue_morse()``:

- ``golden_rhythm(count, length=4.0)``: Returns sorted irrational beat
  positions ``frac(i * phi) * length`` in ``[0, length)``. Compares
  ``count = 5, length = 4.0`` vs ``length = 8.0`` (verifying linear scaling).
- ``thue_morse(n, offset=0)``: Aperiodic binary sequence
  ``popcount(i) % 2``. Compares ``n = 16, offset = 0`` against
  ``offset = 16`` (exact bitwise complement) and ``offset = 1`` (sliding
  window), mapping ``0/1`` to soft/accented velocities.

Renders 16 bars to ``12_golden_and_thue_morse.mid``.
"""

import pathlib
import typing

import subsequence
import subsequence.sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
PITCHES = [60, 62, 63, 65, 67, 70, 72]

# 1. golden_rhythm linear scaling check.
gr_4 = su.golden_rhythm(count=5, length=4.0)
gr_8 = su.golden_rhythm(count=5, length=8.0)
assert len(gr_4) == 5
assert len(gr_8) == 5
for a, b in zip(gr_4, gr_8):
	assert abs(b - 2.0 * a) < 1e-9

# 2. thue_morse bitwise complement check.
tm_0 = su.thue_morse(n=16, offset=0)
tm_16 = su.thue_morse(n=16, offset=16)
tm_1 = su.thue_morse(n=16, offset=1)
assert len(tm_0) == 16
assert tm_16 == [1 - x for x in tm_0]
assert tm_1 == tm_0[1:] + [su.thue_morse(1, offset=16)[0]]

composition = subsequence.Composition(bpm=112, key="C", scale="minor", seed=1)


def play_thue_morse (p: subsequence.PatternBuilder, bits: typing.List[int]) -> None:

	"""Map binary Thue-Morse bits to soft (58) and accented (108) velocities."""

	for i, bit in enumerate(bits):
		velocity = 108 if bit else 58
		pitch = PITCHES[i % len(PITCHES)]
		p.note(pitch=pitch, beat=i * 0.25, velocity=velocity, duration=0.2)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def golden_and_tm (p: subsequence.PatternBuilder) -> None:

	"""Alternate golden-ratio onsets and Thue-Morse accent streams."""

	phase = p.cycle // 4

	if phase == 0:
		for i, beat in enumerate(gr_4):
			p.note(pitch=PITCHES[i % len(PITCHES)], beat=beat, velocity=92, duration=0.45)
	elif phase == 1:
		# Fold the 8-beat golden rhythm across bar pairs.
		bar_start = 0.0 if p.cycle % 2 == 0 else 4.0
		bar_end = bar_start + 4.0
		for i, beat in enumerate(gr_8):
			if bar_start <= beat < bar_end:
				p.note(pitch=PITCHES[i % len(PITCHES)], beat=beat - bar_start, velocity=96, duration=0.5)
	elif phase == 2:
		play_thue_morse(p, tm_0 if p.cycle % 2 == 0 else tm_16)
	else:
		play_thue_morse(p, tm_1)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
