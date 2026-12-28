"""Didactic example 05 - Progression.extend: chord extensions and decorations.

Focuses exclusively on ``Progression.extend(*extensions, only=None)``:

- ``*extensions``: Any of ``7``, ``9``, ``11``, ``13`` (stacked tertian
  extensions), ``"6"``, ``"sus2"``, ``"sus4"`` and ``"add9"``.
- ``only``: 1-based slot numbers that receive the decoration. ``None`` decorates
  every span.

The base progression is ``["C", "Am", "F", "G"]`` at four beats per chord and
four 4-bar passes compare, at a fixed root of 60 and identical rhythm:

1. No extension (base triads).
2. ``.extend(7)`` on every span.
3. ``.extend(7, 9, only=[2, 4])`` - ninths on slots 2 and 4 only.
4. ``.extend("sus4", only=[1])`` plus ``.extend("add9", only=[3])`` - suspended
   and added-note decorations on separate slots.

Chaining ``extend`` accumulates decorations on a span (``sus4`` then ``add9`` on
the same slot gives ``sus4add9``), so the two decorations use different slots.

Assertions confirm:

- The base progression is immutable - ``extend`` returns a new value.
- Diatonic degrees take their seventh from the bound key: ``V`` is ``G7`` in C
  major and ``Em7`` in A natural minor (the spec's ``E7`` assumes a harmonic-minor
  dominant; the real API reads the seventh from the scale in use).
- A secondary ``V/V`` takes its target's dominant seventh (``D7``), ``bVII`` and
  the non-diatonic ``II`` receive a major seventh.

Renders 16 bars to ``05_progression_extend.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
ROOT = 60

BASE = subsequence.progression(["C", "Am", "F", "G"], beats=4)

SEVENTHS = BASE.extend(7)
NINTHS = BASE.extend(7, 9, only=[2, 4])
DECORATED = BASE.extend("sus4", only=[1]).extend("add9", only=[3])

VARIANTS = [BASE, SEVENTHS, NINTHS, DECORATED]


def names (prog: subsequence.Progression) -> list:

	"""Chord labels of a concrete progression, one per span."""

	return [span.label(0, "ionian") for span in prog.spans]


# Immutability: the base progression keeps its triads whatever was derived from it.
assert names(BASE) == ["C", "Am", "F", "G"]
assert BASE.spans[0].extensions == ()
assert SEVENTHS is not BASE

assert names(SEVENTHS) == ["Cmaj7", "Am7", "Fmaj7", "Gmaj7"]
assert names(NINTHS) == ["C", "Am9", "F", "Gmaj9"]
assert names(DECORATED) == ["Csus4", "Am", "Fadd9", "G"]
assert BASE.extend(7, 9, only=[2, 4]).spans[0].extensions == ()

# Slot numbers are 1-based and untouched slots keep their triad voicing.
assert [len(span.tones(ROOT)) for span in NINTHS.spans] == [3, 5, 3, 5]
assert [len(span.tones(ROOT)) for span in DECORATED.spans] == [3, 3, 4, 3]

# Key-bound numerals: sevenths come from the key and scale they resolve in.
DEGREES = subsequence.progression([1, 6, 4, 5], beats=4)
assert names(DEGREES.extend(7).resolve("C", "ionian")) == ["Cmaj7", "Am7", "Fmaj7", "G7"]
assert names(DEGREES.extend(7).resolve("A", "aeolian")) == ["Am7", "Fmaj7", "Dm7", "Em7"]

ROMANS = subsequence.progression([1, "V/V", "bVII", "II"], beats=4).extend(7).resolve("C", "ionian")
assert names(ROMANS) == ["Cmaj7", "D7", "A#maj7", "Dmaj7"]

composition = subsequence.Composition(bpm=90, key="C", scale="ionian", seed=5)


@composition.pattern(channel=CHORD_CHANNEL, bars=4)
def decorated (p: subsequence.PatternBuilder) -> None:

	"""Play one variant per 4-bar pass as block chords on the same rhythm."""

	variant = VARIANTS[p.cycle % len(VARIANTS)]

	for chord, start, length in p.progression(variant, harmonic_rhythm=4):
		p.chord(chord, root=ROOT, velocity=84, duration=length - 0.25, beat=start)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
