"""Didactic example 05 - p.transpose chromatic shift and range filtering.

Demonstrates ``PatternBuilder.transpose(semitones, within=None)`` shifting a
melodic arpeggio by ``+7`` or ``-7`` semitones. When ``within=(low, high)`` is
given, transposed notes outside the bounds are dropped rather than folded or
clamped.

Soft framing tones mark the ``within=(48, 72)`` boundaries across sections.

Renders 16 bars to ``05_p_transpose.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

TRANSPOSED_CHANNEL = 1
FRAME_CHANNEL = 2
BASS_CHANNEL = 3

WITHIN_RANGE = (48, 72)

composition = subsequence.Composition(bpm=112, key="C", scale="ionian", seed=42)
composition.form([
	subsequence.Section("up_open", bars=4),
	subsequence.Section("up_bounded", bars=4),
	subsequence.Section("down_open", bars=4),
	subsequence.Section("down_bounded", bars=4),
], loop=True)
composition.harmony(progression=["Cmaj7", "Am7", "Fmaj7", "G7"], cycle_beats=4)


@composition.pattern(channel=TRANSPOSED_CHANNEL, beats=4)
def transposed_line (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Contrast open vs within=(48, 72) filtered transposition on chord tones."""

	tones = chord.tones(root=52, count=6)
	p.arpeggio(tones, beat=0.0, span=3.5, spacing=0.5, velocity=(68, 88), direction="low_to_high_and_back")

	sec_name = p.section.name if p.section is not None else "up_open"
	if sec_name == "up_open":
		p.transpose(semitones=7)
	elif sec_name == "up_bounded":
		p.transpose(semitones=7, within=WITHIN_RANGE)
	elif sec_name == "down_open":
		p.transpose(semitones=-7)
	else:
		p.transpose(semitones=-7, within=WITHIN_RANGE)


@composition.pattern(channel=FRAME_CHANNEL, beats=4)
def range_markers (p: subsequence.PatternBuilder) -> None:

	"""Whisper boundary markers at MIDI 48 and 72 to frame the within window."""

	p.note(48, beat=0.0, duration=3.5, velocity=(42, 50))
	p.note(72, beat=0.0, duration=3.5, velocity=(42, 50))


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Ground each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(78, 88))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
