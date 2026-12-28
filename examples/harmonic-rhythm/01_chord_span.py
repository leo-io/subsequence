"""Didactic example 01 - ChordSpan immutable voicing decorations.

Focuses on ``subsequence.ChordSpan`` and layering decorations one step at a
time while keeping every prior immutable reference intact:

- ``chord``: A concrete ``Chord`` (``parse_chord("C")``), a key-relative
  ``RomanChord``, or a ``PitchSet``.
- ``beats``: Span length in beats (``4.0``).
- ``extensions``: Tuple of extension markers (``(7,)`` deepens C major to a
  major seventh, printing ``Cmaj7``).
- ``bass``: Slash/pedal bass as a note name (``"E"``), pitch-class ``int``, or
  ``"tonic"``. Note that a string ``bass`` leaves ``is_concrete`` as ``False``
  until ``.resolve(key_pc=...)`` converts it to a pitch-class ``int``.
- ``inversion``: Chord inversion index (``0`` = root position, ``1`` = first
  inversion).
- ``spread``: Voicing spread (``"close"``, ``"open"`` drop-2, or ``"wide"``
  drop-2-and-4).
- ``extension_intervals``: Optional pre-computed semitone offsets (defaults to
  ``None``, deriving extensions from the chord's own colour).

Assertions confirm immutability, ``.is_concrete``, ``.is_decorated``,
``.label()``, ``.decorated_intervals()`` (computed before inversion, spread,
and bass), and ``.tones(root=60)`` (raising ``ValueError`` on unresolved
relative spans).

Renders 16 bars to ``01_chord_span.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1

bare = subsequence.ChordSpan(subsequence.parse_chord("C"), beats=4.0)
with_seventh = subsequence.ChordSpan(bare.chord, beats=bare.beats, extensions=(7,))
with_bass = subsequence.ChordSpan(
	with_seventh.chord,
	beats=with_seventh.beats,
	extensions=with_seventh.extensions,
	bass="E",
)
with_bass_resolved = with_bass.resolve(key_pc=0)
with_inversion = subsequence.ChordSpan(
	with_bass_resolved.chord,
	beats=with_bass_resolved.beats,
	extensions=with_bass_resolved.extensions,
	bass=with_bass_resolved.bass,
	inversion=1,
)
with_spread = subsequence.ChordSpan(
	with_inversion.chord,
	beats=with_inversion.beats,
	extensions=with_inversion.extensions,
	bass=with_inversion.bass,
	inversion=with_inversion.inversion,
	spread="open",
)

# Verify immutability and decoration flags.
assert bare.is_concrete is True
assert bare.is_decorated is False
assert bare.label() == "C"
assert bare.decorated_intervals() == [0, 4, 7]
assert bare.tones(root=60) == [60, 64, 67]

assert with_seventh.is_concrete is True
assert with_seventh.is_decorated is True
assert with_seventh.label() == "Cmaj7"
assert with_seventh.decorated_intervals() == [0, 4, 7, 11]
assert with_seventh.tones(root=60) == [60, 64, 67, 71]

# A string bass stays unresolved (is_concrete=False) until .resolve(key_pc=...) pins it to a pitch class.
assert with_bass.is_concrete is False
assert with_bass.is_decorated is True
assert with_bass.label() == "Cmaj7/E"

# Relative RomanChord spans raise ValueError on .tones(root=60).
relative_span = subsequence.progression(["I"]).spans[0]
assert relative_span.is_concrete is False
try:
	relative_span.tones(root=60)
except ValueError:
	pass
else:
	raise AssertionError("Expected ValueError for unresolved RomanChord span")

assert with_bass_resolved.is_concrete is True
assert with_bass_resolved.label() == "Cmaj7/E"
assert with_bass_resolved.decorated_intervals() == [0, 4, 7, 11]

# Inversion and spread do not alter decorated_intervals() (pre-inversion/spread/bass).
assert with_inversion.decorated_intervals() == [0, 4, 7, 11]
assert with_spread.decorated_intervals() == [0, 4, 7, 11]
assert with_inversion.tones(root=60) != with_bass_resolved.tones(root=60)
assert with_spread.tones(root=60) != with_inversion.tones(root=60)

# Prior references remain unchanged.
assert bare.extensions == ()
assert bare.bass is None
assert bare.inversion == 0
assert bare.spread is None

STAGES = [bare, with_seventh, with_bass_resolved, with_inversion]
ALL_STAGES = [bare, with_seventh, with_bass_resolved, with_inversion, with_spread]

for stage in ALL_STAGES:
	print(
		f"{stage.label():<10} concrete={str(stage.is_concrete):<5} "
		f"decorated={str(stage.is_decorated):<5} "
		f"intervals={stage.decorated_intervals()} tones={stage.tones(root=60)}"
	)

composition = subsequence.Composition(bpm=100, key="C", scale="ionian", seed=10)


@composition.pattern(channel=CHORD_CHANNEL, beats=4)
def chord_span_demo (p: subsequence.PatternBuilder) -> None:

	"""Cycle through each ChordSpan decoration layer across 16 bars."""

	span = ALL_STAGES[p.cycle % len(ALL_STAGES)]
	for pitch in span.tones(root=60):
		p.note(pitch=pitch, beat=0.0, duration=3.8, velocity=86)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
