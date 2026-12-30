"""Build a whole-tone bridge with a moving bass under augmented triads.

Six roots share just two triads. The bass makes the selected root audible.
Use end=1 to return to F without a seven-degree cadence.

Run this file to print the changes and render 8 bars to 12_whole_tone_bridge.mid.
"""

import pathlib

import subsequence


phrase = subsequence.Progression.generate(
	style=subsequence.ScaleGraph("whole_tone"), key="F", bars=8, beats=4,
	pins={4: 6}, end=1, key_pull=0.15, seed=23,
)

composition = subsequence.Composition(key="F", bpm=118, seed=31)
composition.harmony(progression=phrase)


@composition.pattern(channel=1, beats=4)
def chords (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	p.note(chord.root_note(36), beat=0, velocity=91, duration=3.75)
	p.chord(chord, root=60, beat=0.5, duration=3, velocity=68)


if __name__ == "__main__":
	print(phrase.describe())
	composition.render(bars=8, filename=str(pathlib.Path(__file__).with_suffix(".mid")))
