"""Didactic example 05 - p.program_change and subsequence.bank_select.

Demonstrates ``PatternBuilder.program_change(program, beat, bank_msb,
bank_lsb)`` and ``subsequence.bank_select(bank)`` switching patches cleanly
ahead of voice-led C-major harmony and bass.

Renders 16 bars to ``05_p_program_change.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

SYNTH_CHANNEL = 1
BASS_CHANNEL = 2

composition = subsequence.Composition(bpm=120, key="C", scale="major", seed=42)
composition.harmony(style="functional_major", cycle_beats=4, key_pull=0.3)


@composition.pattern(channel=SYNTH_CHANNEL, beats=4, voice_leading=True)
def patch_switcher (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Switch program/bank before playing the bar's chord."""

	phase = p.cycle % 4
	if phase == 0:
		p.program_change(12, beat=0.0)
	elif phase == 1:
		p.program_change(12, beat=0.0, bank_msb=2)
	elif phase == 2:
		bank_msb, bank_lsb = subsequence.bank_select(2 * 128 + 4)
		p.program_change(12, beat=0.0, bank_msb=bank_msb, bank_lsb=bank_lsb)
	else:
		p.program_change(0, beat=0.0, bank_msb=0, bank_lsb=0)

	p.strum(chord, root=60, count=4, spacing=0.04, direction="low_to_high", velocity=(68, 84), legato=0.9)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
