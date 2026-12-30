"""Bind one extended progression to two keys.

Keep the phrase relative until both versions are ready. Listen to the ninth
on the third chord of each pass, where the explicit source supplies the notes.

Run this file to print the changes and render 8 bars to 07_borrow_extensions.mid.
"""

import pathlib

import subsequence


phrase = subsequence.progression([1, 4, 5, 1], beats=4)
phrase = phrase.borrow(3, source="harmonic_minor").extend(9, only=[3])

# resolve() fixes the pitches. Both versions can now share one playback clock.
in_c = phrase.resolve("C")
in_d = phrase.resolve("D")
composition = subsequence.Composition(key="C", bpm=108, seed=42)
composition.harmony(progression=in_c + in_d)

if __name__ == "__main__":
	print("Bars 1-4", in_c.describe())
	print("Bars 5-8", in_d.describe())


@composition.pattern(channel=1, beats=4)
def chords (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	p.chord(chord, root=55, velocity=80, duration=3.5)


if __name__ == "__main__":
	composition.render(bars=8, filename=str(pathlib.Path(__file__).with_suffix(".mid")))
