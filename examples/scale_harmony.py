"""Compare borrowed Dorian IV7 with a live Dorian walk."""

import subsequence


composition = subsequence.Composition(key="D")
composition.harmony(style=subsequence.ScaleGraph("dorian"), cycle_beats=4)
composition.pin_chord(2, 4)


@composition.pattern(channel=1, beats=4)
def chords (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	p.chord(chord, root=52, velocity=80, count=3, legato=0.9)


if __name__ == "__main__":
	print(subsequence.progression([1, "IV7", 5]).borrow(2, source="dorian").resolve("D").describe())
	composition.play()
