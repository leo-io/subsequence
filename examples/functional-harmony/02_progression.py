"""Didactic example 02 - Progression and progression() factory construction.

Compares direct ``Progression(spans)`` construction with the ``progression()``
factory across concrete chord symbols, scale degrees, Roman numerals, and
seeded graph generation:

- ``source``: Concrete chord symbols (``["C", "Am", "F", "G"]``), integer scale
  degrees (``[1, 6, 4, 5]``), or Roman numerals (``["I", "vi", "IV", "V"]``).
- ``beats``: Uniform beat duration per span (``4.0``) or list of durations.
- ``style``, ``bars``, ``key``, ``scale``, ``seed``: Used when ``source`` is
  ``None`` to generate a progression from a built-in chord graph.
- ``is_concrete``: ``True`` for absolute chord symbols, ``False`` for degrees
  or Roman numerals.
- ``length``: Total duration in beats.
- ``events()``: Returns timed ``ChordEvent`` entries for playback or inspection.

Renders 16 bars to ``02_progression.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
BASS_CHANNEL = 2

# 1) Direct Progression construction from ChordSpan tuples.
direct_prog = subsequence.Progression((
	subsequence.ChordSpan(subsequence.Chord(0, "major"), 4.0),
	subsequence.ChordSpan(subsequence.Chord(9, "minor"), 4.0),
	subsequence.ChordSpan(subsequence.Chord(5, "major"), 4.0),
	subsequence.ChordSpan(subsequence.Chord(7, "major"), 4.0),
))

# 2) Factory from concrete chord symbols.
symbol_prog = subsequence.progression(["C", "Am", "F", "G"], beats=4.0)

# 3) Factory from integer scale degrees.
degree_prog = subsequence.progression([1, 6, 4, 5], beats=4.0)

# 4) Factory from Roman numerals.
roman_prog = subsequence.progression(["I", "vi", "IV", "V"], beats=4.0)

# 5) Factory from a seeded built-in chord graph.
generated_prog = subsequence.progression(
	style="functional_major",
	bars=4,
	beats=4.0,
	key="C",
	scale="ionian",
	seed=42,
)

# Verify .is_concrete, .length, and .events().
assert direct_prog.is_concrete is True
assert symbol_prog.is_concrete is True
assert degree_prog.is_concrete is False
assert roman_prog.is_concrete is False
assert generated_prog.is_concrete is True

assert direct_prog.length == 16.0
assert symbol_prog.length == 16.0
assert degree_prog.length == 16.0
assert roman_prog.length == 16.0
assert generated_prog.length == 16.0

assert len(direct_prog.events()) == 4
assert len(symbol_prog.events()) == 4
assert len(generated_prog.events()) == 4

# Verify direct and factory constructions resolve identically in C ionian.
resolved_direct = direct_prog.resolve("C", "ionian")
resolved_symbol = symbol_prog.resolve("C", "ionian")
resolved_degree = degree_prog.resolve("C", "ionian")
resolved_roman = roman_prog.resolve("C", "ionian")

assert resolved_direct.spans == resolved_symbol.spans
assert resolved_direct.spans == resolved_degree.spans
assert resolved_direct.spans == resolved_roman.spans

composition = subsequence.Composition(bpm=108, key="C", scale="ionian", seed=42)
composition.harmony(progression=roman_prog, cycle_beats=4)


@composition.pattern(channel=CHORD_CHANNEL, beats=4)
def chords (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Play block chords cycling through the 4-bar I-vi-IV-V progression."""

	p.chord(chord.tones(root=60, count=3), velocity=80, duration=3.5)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Play sustained root bass notes under each chord."""

	p.note(chord.tones(root=36, count=1)[0], beat=0.0, velocity=94, duration=3.5)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
