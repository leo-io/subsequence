"""Compare inferred and declared qualities for the same registered intervals.

Both takes follow the same four degrees. Listen for the extra note in bar 6,
where the second registration supplies a seventh chord for degree 4.

Run this file to print the changes and render 8 bars to 11_registered_scale_graph.mid.
"""

import pathlib

import subsequence


intervals = [0, 2, 3, 5, 7, 9, 10]
subsequence.register_scale("example_inferred", intervals)
# A declared table supplies one quality per degree and takes priority over inference.
subsequence.register_scale("example_declared", intervals, qualities=[
	"minor", "minor", "major", "dominant_7th", "minor", "diminished", "major",
])


def preview (name: str) -> subsequence.Progression:

	return subsequence.Progression.generate(
		style=subsequence.ScaleGraph(name), key="C", bars=4, beats=4,
		pins={2: 4, 3: 5}, end=1, seed=42,
	)


inferred = preview("example_inferred")
declared = preview("example_declared")
composition = subsequence.Composition(key="C", bpm=108, seed=42)
composition.harmony(progression=inferred + declared)

if __name__ == "__main__":
	print("Inferred", inferred.describe())
	print("Declared", declared.describe())


@composition.pattern(channel=1, beats=4)
def chords (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	p.chord(chord, root=55, velocity=80, duration=3.5)


if __name__ == "__main__":
	composition.render(bars=8, filename=str(pathlib.Path(__file__).with_suffix(".mid")))
