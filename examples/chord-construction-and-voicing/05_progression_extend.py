"""Didactic example 05 - Progression.extend: chord extensions and decorations.

Demonstrates ``Progression.extend(*extensions, only=None)`` returning new
immutable progressions with stacked tertian extensions (``7``, ``9``, ``11``,
``13``) and decorations (``"6"``, ``"sus2"``, ``"sus4"``, ``"add9"``).

Four 4-bar sections move from plain triads through full sevenths, selective
ninths (``only=[2, 4]``), and chained ``sus4`` / ``add9`` colours.

Renders 16 bars to ``05_progression_extend.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
BASS_CHANNEL = 2
MELODY_CHANNEL = 3

BASE = subsequence.progression([1, 6, 4, 5], beats=4)
SEVENTHS = BASE.extend(7)
NINTHS = BASE.extend(7, 9, only=[2, 4])
DECORATED = BASE.extend("sus4", only=[1]).extend("add9", only=[3])

composition = subsequence.Composition(bpm=90, key="C", scale="ionian", seed=5)
composition.form([
	subsequence.Section("triads", bars=4),
	subsequence.Section("sevenths", bars=4),
	subsequence.Section("ninths", bars=4),
	subsequence.Section("decorated", bars=4),
], loop=True)
composition.harmony(cycle_beats=4)
composition.section_chords("triads", BASE)
composition.section_chords("sevenths", SEVENTHS)
composition.section_chords("ninths", NINTHS)
composition.section_chords("decorated", DECORATED)

LEAD_STATE = subsequence.MelodicState(key="C", mode="ionian", low=67, high=84, chord_weight=0.7)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def extended_chords (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Voice each section's extended progression smoothly."""

	count = 5 if p.section is not None and p.section.name == "ninths" else 4
	p.strum(chord, root=60, count=count, spacing=0.04, direction="low_to_high", velocity=(66, 84), legato=0.88)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Root and fifth motion beneath the evolving extensions."""

	low = chord.bass_note(48, octave_offset=-1)
	p.note(low, beat=0.0, velocity=(86, 96), duration=2.4)
	if p.cycle % 2 == 1:
		p.note(chord.root_note(48), beat=3.0, velocity=(66, 76), duration=0.8)


@composition.pattern(channel=MELODY_CHANNEL, beats=4)
def melody (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sing a sparse chord-aware line that highlights the added tensions."""

	if p.cycle >= 4:
		p.melody(LEAD_STATE, spacing=1.0, velocity=(62, 80), duration=0.8, chord_tones=chord.tones(root=72))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
