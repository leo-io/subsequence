"""Turn a Dorian loop into a finished phrase.

Compare the open-ended first pass with a soft A to Em close in bars 7-8.
A strong cadence would require D sharp, outside E Dorian.

Run this file to print the changes and render 8 bars to 06_dorian_close.mid.
"""

import pathlib

import subsequence


graph = subsequence.ScaleGraph("dorian")
loop = subsequence.Progression.generate(
	style=graph, key="E", bars=4, beats=4, pins={2: 3}, end=7, seed=37,
)
ending = subsequence.Progression.generate(
	style=graph, key="E", bars=4, beats=4, pins={2: 3}, cadence="soft", seed=37,
)
phrase = loop + ending

composition = subsequence.Composition(key="E", bpm=96, seed=31)
composition.harmony(progression=phrase)


@composition.pattern(channel=1, beats=4)
def chords (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	p.chord(chord, root=55, velocity=78, duration=3.5)


if __name__ == "__main__":
	print(phrase.describe())
	composition.render(bars=8, filename=str(pathlib.Path(__file__).with_suffix(".mid")))
