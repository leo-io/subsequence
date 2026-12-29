"""Didactic example 01 - Chord: root pitch class plus quality.

Demonstrates ``subsequence.Chord(root_pc, quality)`` and its query methods:

- ``.intervals()``: Semitone offsets from the root.
- ``.name()``: Human-readable chord symbol (for example ``Cm7`` or ``Gm7``).
- ``.root_note(target)``: Nearest realised MIDI root to ``target``.
- ``.bass_note(target, octave_offset=-1)``: Root shifted by whole octaves.
- ``.tones(root, inversion, count)``: Realised MIDI pitches; ``count`` larger
  than the chord stacks tones an octave higher.

Four 4-bar sections move through ``Chord(0, "major")``, ``Chord(0, "minor_7th")``,
``Chord(7, "minor_7th")``, and octave-stacked ``Chord(0, "major")`` with a
``bass_note`` anchor and a gentle upper chord-tone pulse.

Renders 16 bars to ``01_chord.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
BASS_CHANNEL = 2
LEAD_CHANNEL = 3

C_MAJOR = subsequence.Chord(0, "major")
C_MINOR_7 = subsequence.Chord(0, "minor_7th")
G_MINOR_7 = subsequence.Chord(7, "minor_7th")

composition = subsequence.Composition(bpm=92, key="C", scale="ionian", seed=1)
composition.form([
	subsequence.Section("triad", bars=4, key="C", scale="ionian"),
	subsequence.Section("minor_7th", bars=4, key="C", scale="dorian"),
	subsequence.Section("shifted_root", bars=4, key="G", scale="dorian"),
	subsequence.Section("stacked", bars=4, key="C", scale="ionian"),
], loop=True)
composition.harmony(cycle_beats=4)
composition.section_chords("triad", subsequence.Progression((subsequence.ChordSpan(C_MAJOR, 16.0),)))
composition.section_chords("minor_7th", subsequence.Progression((subsequence.ChordSpan(C_MINOR_7, 16.0),)))
composition.section_chords("shifted_root", subsequence.Progression((subsequence.ChordSpan(G_MINOR_7, 16.0),)))
composition.section_chords("stacked", subsequence.Progression((subsequence.ChordSpan(C_MAJOR, 16.0),)))


@composition.pattern(channel=CHORD_CHANNEL, beats=4)
def chords (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Voice each section's Chord with evolving count, inversion and strum."""

	in_stacked = p.section is not None and p.section.name == "stacked"
	count = 6 if in_stacked else None
	inversion = p.cycle % 3 if p.rng.random() < 0.65 else 0

	if p.cycle % 2 == 0:
		p.chord(chord, root=60, inversion=inversion, count=count, velocity=(68, 86), legato=0.88)
	else:
		p.strum(chord, root=60, inversion=inversion, count=count, velocity=(66, 84), spacing=0.05, direction="low_to_high", legato=0.85)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note() and an occasional fifth reply."""

	low = chord.bass_note(48, octave_offset=-1)
	p.note(low, beat=0.0, velocity=(88, 98), duration=2.6)
	if p.cycle % 2 == 1:
		p.note(chord.root_note(48), beat=3.0, velocity=(68, 78), duration=0.8)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def top_line (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Outline upper chord.tones() so each quality's colour is heard clearly."""

	tones = chord.tones(root=72, inversion=p.cycle % 2, count=4)
	for index, beat in enumerate((0.5, 1.5, 2.5)):
		if p.rng.random() < 0.85:
			p.note(tones[(index + p.cycle) % len(tones)], beat=beat, velocity=(58, 76), duration=0.75)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
