"""Didactic example 06 - p.legato gap-relative note lengths.

Demonstrates ``PatternBuilder.legato(ratio)`` filling a fraction of each
onset-to-onset gap (wrapping around the bar end) over D-dorian harmony and
bass.

Renders 16 bars to ``06_p_legato.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHANNEL = 1
BASS_CHANNEL = 2
ONSETS = [0.0, 0.5, 1.5, 3.0]
RATIOS = [0.5, 1.0, 0.5, 1.0]

composition = subsequence.Composition(bpm=104, key="D", scale="dorian", seed=42)
composition.harmony(style="dorian_minor", cycle_beats=4, key_pull=0.3)


@composition.pattern(channel=CHANNEL, beats=4)
def legato_line (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Alternate mezzo-staccato (0.5) and full legato (1.0) on uneven onsets."""

	for pitch, beat in zip(chord.tones(root=62, count=4), ONSETS):
		p.note(pitch, beat=beat, velocity=(74, 92), duration=0.1)
	p.legato(ratio=RATIOS[(p.cycle // 4) % len(RATIOS)])


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
