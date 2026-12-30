"""Didactic example 02 - Progression and progression() factory construction.

Compares direct ``Progression(spans)`` construction with the ``progression()``
factory across concrete chord symbols, integer scale degrees, Roman numerals,
and seeded graph generation.

The first four 4-bar sections all resolve identically to ``C, Am, F, G`` with
four beats per chord in C major.  The fifth 4-bar section is clearly separated
as seeded generation via ``progression(style="functional_major", ...)``.

Run: ``uv run python examples/functional-harmony/02_progression.py``
Inputs: none.
Expected output: renders 20 bars to ``02_progression.mid``.
"""

import pathlib
import typing

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
BASS_CHANNEL = 2
ARP_CHANNEL = 3

DIRECT_PROG = subsequence.Progression((
	subsequence.ChordSpan(subsequence.Chord(0, "major"), 4.0),
	subsequence.ChordSpan(subsequence.Chord(9, "minor"), 4.0),
	subsequence.ChordSpan(subsequence.Chord(5, "major"), 4.0),
	subsequence.ChordSpan(subsequence.Chord(7, "major"), 4.0),
))
SYMBOL_PROG = subsequence.progression(["C", "Am", "F", "G"], beats=4.0)
DEGREE_PROG = subsequence.progression([1, 6, 4, 5], beats=4.0)
ROMAN_PROG = subsequence.progression(["I", "vi", "IV", "V"], beats=4.0)
GENERATED_PROG = subsequence.progression(
	style="functional_major",
	bars=4,
	beats=4.0,
	key="C",
	scale="ionian",
	seed=42,
)

SECTION_CONSTRUCTIONS: typing.Tuple[typing.Tuple[str, subsequence.Progression], ...] = (
	("direct", DIRECT_PROG),
	("symbols", SYMBOL_PROG),
	("degrees", DEGREE_PROG),
	("roman", ROMAN_PROG),
	("generated", GENERATED_PROG),
)

composition = subsequence.Composition(bpm=108, key="C", scale="ionian", seed=42)
composition.form([
	subsequence.Section(name, bars=4)
	for name, _ in SECTION_CONSTRUCTIONS
], loop=True)
composition.harmony(cycle_beats=4)
for name, prog in SECTION_CONSTRUCTIONS:
	composition.section_chords(name, prog)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def chords (p, chord):

	"""Voice each section's constructed Progression with natural dynamics."""

	p.strum(chord, root=60, count=4, spacing=0.04, direction="low_to_high", velocity=(68, 86), legato=0.88)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p, chord):

	"""Anchor each chord change with chord.bass_note()."""

	low = chord.bass_note(48, octave_offset=-1)
	p.note(low, beat=0.0, velocity=(88, 98), duration=2.6)
	if p.cycle % 2 == 1:
		p.note(chord.root_note(48), beat=3.0, velocity=(66, 76), duration=0.8)


@composition.pattern(channel=ARP_CHANNEL, beats=4)
def halo (p, chord):

	"""Add gentle upper movement from bar 5 onwards."""

	if p.cycle >= 4:
		p.arpeggio(chord, root=72, count=3, beat=1.0, span=2.5, spacing=0.5, velocity=(54, 72), direction="forward_and_back")


if __name__ == "__main__":

	composition.render(bars=20, filename=OUTPUT_MIDI, split_channels=False)
