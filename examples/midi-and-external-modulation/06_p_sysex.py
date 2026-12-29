"""Didactic example 06 - p.sysex scheduled System Exclusive messages.

Demonstrates ``PatternBuilder.sysex(data, beat)`` sending both ``List[int]``
and ``bytes`` 7-bit SysEx payloads (without ``0xF0``/``0xF7`` framing) over
voice-led G-major harmony and bass.

Renders 16 bars to ``06_p_sysex.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

SYNTH_CHANNEL = 1
BASS_CHANNEL = 2
LIST_PAYLOAD = [0x7D, 0x01, 0x02, 0x03]
BYTES_PAYLOAD = bytes([0x7D, 0x04, 0x05, 0x06])

composition = subsequence.Composition(bpm=120, key="G", scale="major", seed=42)
composition.harmony(style="functional_major", cycle_beats=4, key_pull=0.3)


@composition.pattern(channel=SYNTH_CHANNEL, beats=4, voice_leading=True)
def sysex_part (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Schedule List[int] and bytes SysEx messages alongside voice-led chords."""

	p.sysex(LIST_PAYLOAD, beat=0.0)
	p.sysex(BYTES_PAYLOAD, beat=2.0)
	p.strum(chord, root=55, count=4, spacing=0.04, direction="low_to_high", velocity=(66, 82), legato=0.9)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
