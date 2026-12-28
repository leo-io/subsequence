"""Didactic example 02 - parse_chord: chord symbols into Chord objects.

Focuses exclusively on ``subsequence.parse_chord(name)``:

- ``name``: A root (``A``-``G`` with optional ``#`` or ``b``) followed by a
  quality suffix. The empty suffix is a major triad.

Every symbol below is compared against direct ``Chord(root_pc, quality)``
construction, asserting identical ``root_pc``, ``quality`` and ``.intervals()``:

- Natural, sharp and flat roots: ``C``, ``F#m``, ``Bbmaj7``, ``Dm7b5``, ``G7``,
  ``E°7``, ``Asus4`` and ``C+``.
- Alternate root spellings: ``Cb`` is pitch class 11 and ``E#`` is pitch class 5.
- Suffix aliases that must resolve to one quality: ``min`` / ``-`` for minor,
  ``M`` / ``maj`` for major (and ``M7`` for ``maj7``), ``o`` / ``°`` / ``dim`` for
  diminished, ``ø`` / ``ø7`` / ``m7b5`` for half-diminished, ``sus`` / ``sus4`` and
  ``dom7`` / ``7`` for dominant seventh.

The render plays the eight primary symbols one per bar, twice, at a fixed root
of 60 with a constant block-chord rhythm. A fixed seed is set for repeatability.

Renders 16 bars to ``02_parse_chord.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
ROOT = 60

# (symbol, root_pc, quality) - the direct Chord(root_pc, quality) comparison.
SYMBOLS = [
	("C", 0, "major"),
	("F#m", 6, "minor"),
	("Bbmaj7", 10, "major_7th"),
	("Dm7b5", 2, "half_diminished_7th"),
	("G7", 7, "dominant_7th"),
	("E°7", 4, "diminished_7th"),
	("Asus4", 9, "sus4"),
	("C+", 0, "augmented"),
	# Alternate spellings of a root.
	("Cb", 11, "major"),
	("E#", 5, "major"),
]

for symbol, root_pc, quality in SYMBOLS:
	parsed = subsequence.parse_chord(symbol)
	direct = subsequence.Chord(root_pc, quality)
	assert parsed.root_pc == direct.root_pc
	assert parsed.quality == direct.quality
	assert parsed.intervals() == direct.intervals()

# Suffix aliases: every spelling in a group resolves to the same quality.
ALIASES = {
	"minor": ["Cm", "Cmin", "C-"],
	"major": ["C", "CM", "Cmaj"],
	"major_7th": ["Cmaj7", "CM7"],
	"diminished": ["Cdim", "Co", "C°"],
	"half_diminished_7th": ["Cø", "Cø7", "Cm7b5"],
	"sus4": ["Csus", "Csus4"],
	"dominant_7th": ["C7", "Cdom7"],
}

for quality, spellings in ALIASES.items():
	for spelling in spellings:
		parsed = subsequence.parse_chord(spelling)
		assert parsed.quality == quality
		assert parsed.intervals() == subsequence.Chord(0, quality).intervals()

# A typo or a slash bass is refused rather than silently misread.
for bad_name in ("H", "Cxyz", "C/E"):
	try:
		subsequence.parse_chord(bad_name)
	except ValueError:
		pass
	else:
		raise AssertionError(bad_name)

composition = subsequence.Composition(bpm=96, key="C", scale="ionian", seed=2)

PLAYED = [subsequence.parse_chord(symbol) for symbol, _, _ in SYMBOLS[:8]]


@composition.pattern(channel=CHORD_CHANNEL, bars=1)
def symbols (p: subsequence.PatternBuilder) -> None:

	"""Block-chord one parsed symbol per bar, cycling through the eight symbols."""

	chord = PLAYED[p.cycle % len(PLAYED)]

	p.chord(chord, root=ROOT, velocity=84, duration=3.5)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
