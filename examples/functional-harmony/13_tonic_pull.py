"""Compare a roaming verse with a more tonic-centred refrain.

Keep the random seed fixed and change only key_pull. Count the returns
to A minor in each eight-bar pass.

Run this file to print the changes and render 16 bars to 13_tonic_pull.mid.
"""

import pathlib

import subsequence


def take (pull: float) -> subsequence.Progression:

	return subsequence.Progression.generate(
		style=subsequence.ScaleGraph("aeolian"), key="A", bars=8, beats=4,
		key_pull=pull, seed=54,
	)


phrase = take(0.05) + take(0.95)

composition = subsequence.Composition(key="A", bpm=126, seed=31)
composition.harmony(progression=phrase)


@composition.pattern(channel=1, beats=4)
def chords (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	p.chord(chord, root=53, beat=0, duration=1.25, velocity=87)
	p.chord(chord, root=53, beat=2.5, duration=1, velocity=69)


if __name__ == "__main__":
	print(phrase.describe())
	composition.render(bars=16, filename=str(pathlib.Path(__file__).with_suffix(".mid")))
