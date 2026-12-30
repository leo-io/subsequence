"""Generate two takes with the same constraints and different seeds.

Compare the printed results. The seed controls the free choices while the
pin, exclusion and ending apply to both takes.

Run this file to print the changes and render 16 bars to 11_scale_graph.mid.
"""

import pathlib

import subsequence


graph = subsequence.ScaleGraph("dorian")


def take (seed: int) -> subsequence.Progression:

	return subsequence.Progression.generate(
		style=graph, key="D", bars=8, beats=4, seed=seed,
		pins={3: 4},  # Slot 3 must use degree 4.
		avoid=[6],    # Exclude degree 6 throughout.
		end=1,        # Finish on degree 1.
	)


first = take(12)
second = take(13)
composition = subsequence.Composition(key="D", bpm=112, seed=42)
composition.harmony(progression=first + second)

if __name__ == "__main__":
	print("Seed 12", first.describe())
	print("Seed 13", second.describe())


@composition.pattern(channel=1, beats=4)
def chords (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	p.chord(chord, root=55, velocity=80, duration=3.5)


if __name__ == "__main__":
	composition.render(bars=16, filename=str(pathlib.Path(__file__).with_suffix(".mid")))
