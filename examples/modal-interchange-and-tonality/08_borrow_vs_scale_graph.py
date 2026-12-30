"""Compare a borrowed G7 in D major with G7 inside a Dorian phrase.

Listen to bars 2 and 6. The same fourth degree leads back to different tonics.

Run this file to print the changes and render 8 bars to 08_borrow_vs_scale_graph.mid.
"""

import pathlib

import subsequence


major = subsequence.progression([1, "IV7", 5, 1], beats=4).borrow(2, source="dorian").resolve("D")
modal = subsequence.Progression.generate(
	style=subsequence.ScaleGraph("dorian"), key="D", bars=4, beats=4,
	pins={2: 4}, end=1, seed=19,
).extend(7, only=[2])
phrase = major + modal

composition = subsequence.Composition(key="D", bpm=104, seed=31)
composition.harmony(progression=phrase)


@composition.pattern(channel=1, beats=4)
def chords (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	p.chord(chord, root=55, velocity=78, duration=3.5)


if __name__ == "__main__":
	print(phrase.describe())
	composition.render(bars=8, filename=str(pathlib.Path(__file__).with_suffix(".mid")))
