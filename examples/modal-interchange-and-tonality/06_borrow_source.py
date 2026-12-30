"""Change the borrowing source for selected slots in a reusable progression.

Each four-bar pass changes one setting. Follow slots 2 and 3 in the printout.

Run this file to print the changes and render 16 bars to 06_borrow_source.mid.
"""

import pathlib

import subsequence


base = subsequence.progression([1, 4, 6, 5], beats=4)

# Slots count from 1. Each call returns a new progression.
borrowed = base.borrow([2, 3], source="aeolian")
changed = borrowed.borrow(2, source="dorian")  # Slot 3 keeps its source.
restored = changed.borrow([2, 3])  # Omitting source toggles borrowed slots off.

composition = subsequence.Composition(key="C", bpm=112, seed=42)
composition.harmony(progression=base + borrowed + changed + restored)

if __name__ == "__main__":
	for name, phrase in [("Original", base), ("Both slots", borrowed), ("New source", changed), ("Restored", restored)]:
		print(name, phrase.describe(key="C"))


@composition.pattern(channel=1, beats=4)
def chords (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	p.chord(chord, root=55, velocity=80, duration=3.5)


if __name__ == "__main__":
	composition.render(bars=16, filename=str(pathlib.Path(__file__).with_suffix(".mid")))
