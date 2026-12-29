"""Didactic example 07 - p.detached guaranteed gap before the next onset.

Demonstrates ``PatternBuilder.detached(beats)`` setting every note duration to
leave a guaranteed silence gap before the next onset (shortening long notes
and extending short notes), over E-aeolian harmony and bass.

Renders 16 bars to ``07_p_detached.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHANNEL = 1
BASS_CHANNEL = 2
ONSETS = [0.0, 0.5, 0.65, 2.0, 3.75]
ORIGINAL = [1.0, 0.05, 1.0, 0.05, 1.0]
GAPS = [0.05, 0.25, 0.05, 0.25]

composition = subsequence.Composition(bpm=108, key="E", scale="aeolian", seed=42)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)


@composition.pattern(channel=CHANNEL, beats=4)
def detached_line (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Alternate narrow (0.05) and wide (0.25) detached gaps across chord tones."""

	for pitch, beat, dur in zip(chord.tones(root=64, count=5), ONSETS, ORIGINAL):
		p.note(pitch, beat=beat, velocity=(74, 92), duration=dur)
	p.detached(GAPS[(p.cycle // 4) % len(GAPS)])


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
