"""Didactic example 07 - su.generate_van_der_corput_sequence.

Focuses exclusively on
``subsequence.sequence_utils.generate_van_der_corput_sequence()`` and its two
parameters:

- ``n``: Number of low-discrepancy points to emit (``8`` vs ``16``).
- ``base``: Radix for van der Corput reflection (``2`` dyadic vs ``3`` triadic).

Strictly deterministic (no ``seed``). Maps low-discrepancy fractions in
``[0.0, 1.0)`` uniformly to MIDI velocities ``50..120`` on identical straight
eighth-note or sixteenth-note attacks across four 4-bar phases (16 bars total).

Renders 16 bars to ``07_su_generate_van_der_corput_sequence.mid``.
"""

import pathlib
import typing

import subsequence
import subsequence.sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
PITCHES = [60, 62, 63, 65, 67, 70, 72]

vdc_b2_n8 = su.generate_van_der_corput_sequence(n=8, base=2)
vdc_b3_n8 = su.generate_van_der_corput_sequence(n=8, base=3)
vdc_b2_n16 = su.generate_van_der_corput_sequence(n=16, base=2)
vdc_b3_n16 = su.generate_van_der_corput_sequence(n=16, base=3)

for seq, expected_len in (
	(vdc_b2_n8, 8),
	(vdc_b3_n8, 8),
	(vdc_b2_n16, 16),
	(vdc_b3_n16, 16),
):
	assert len(seq) == expected_len
	assert all(0.0 <= v < 1.0 for v in seq)

composition = subsequence.Composition(bpm=116, key="C", scale="minor", seed=1)


def place_vdc (p: subsequence.PatternBuilder, values: typing.List[float]) -> None:

	"""Place straight attacks whose velocities reflect ``values`` in ``[0, 1)``."""

	step_beats = 4.0 / len(values)
	for i, val in enumerate(values):
		velocity = int(round(50 + val * 70))
		pitch = PITCHES[i % len(PITCHES)]
		p.note(pitch=pitch, beat=i * step_beats, velocity=velocity, duration=step_beats * 0.8)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def vdc_velocities (p: subsequence.PatternBuilder) -> None:

	"""Compare base 2 vs base 3 at n=8 and n=16 across four 4-bar phases."""

	phase = p.cycle // 4

	if phase == 0:
		place_vdc(p, vdc_b2_n8)
	elif phase == 1:
		place_vdc(p, vdc_b3_n8)
	elif phase == 2:
		place_vdc(p, vdc_b2_n16)
	else:
		place_vdc(p, vdc_b3_n16)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
