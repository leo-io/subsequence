"""Didactic example 07 - su.generate_van_der_corput_sequence.

Demonstrates ``subsequence.sequence_utils.generate_van_der_corput_sequence(n,
base)`` mapping low-discrepancy dyadic (base 2) and triadic (base 3) points
onto dynamic velocity accents over C-minor harmony and bass.

Renders 16 bars to ``07_su_generate_van_der_corput_sequence.mid``.
"""

import pathlib
import typing

import subsequence
import subsequence.sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
PAD_CHANNEL = 2
BASS_CHANNEL = 3
PITCHES = [60, 62, 63, 65, 67, 70, 72]

SEQS: typing.Dict[str, typing.List[float]] = {
	"base2_n8": su.generate_van_der_corput_sequence(n=8, base=2),
	"base3_n8": su.generate_van_der_corput_sequence(n=8, base=3),
	"base2_n16": su.generate_van_der_corput_sequence(n=16, base=2),
	"base3_n16": su.generate_van_der_corput_sequence(n=16, base=3),
}

composition = subsequence.Composition(bpm=116, key="C", scale="minor", seed=1)
composition.form([subsequence.Section(name, bars=4) for name in SEQS], loop=True)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def vdc_velocities (p: subsequence.PatternBuilder) -> None:

	"""Compare base 2 vs base 3 low-discrepancy accents at n=8 and n=16."""

	sec = p.section.name if p.section is not None else "base2_n8"
	values = SEQS[sec]
	step_beats = 4.0 / len(values)
	for i, val in enumerate(values):
		p.note(pitch=PITCHES[i % len(PITCHES)], beat=i * step_beats, velocity=round(50 + val * 66), duration=step_beats * 0.8)


@composition.pattern(channel=PAD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain gentle C-minor harmony behind the van der Corput line."""

	p.chord(chord, root=48, count=3, velocity=(46, 58), legato=0.92)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
