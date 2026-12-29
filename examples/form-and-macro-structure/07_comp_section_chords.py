"""Didactic example 07 - comp.section_chords per-section progressions.

Demonstrates ``Composition.section_chords(section_name, progression)`` binding
distinct progressions to ``"verse"`` and ``"chorus"`` so each re-entry into
``"verse"`` restarts its progression from span 0.

Renders 16 bars to ``07_comp_section_chords.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
BASS_CHANNEL = 2
ARP_CHANNEL = 3

composition = subsequence.Composition(bpm=116, key="D", scale="minor", seed=55)
composition.form([
	subsequence.Section("verse", 4, energy=0.5),
	subsequence.Section("chorus", 8, energy=0.85),
	subsequence.Section("verse", 4, energy=0.55),
], at_end="stop")
composition.section_chords("verse", ["i", "VI", "III", "VII"])
composition.section_chords("chorus", ["i", "iv", "V", "i"])


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def chords (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Voice each section's bound chord progression smoothly."""

	vel = round(54 + 26 * p.energy)
	p.strum(chord, root=52, count=4, spacing=0.04, direction="low_to_high", velocity=(vel - 5, vel + 5), legato=0.9)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Play chord.bass_note() on beats 1 and 3."""

	low = chord.bass_note(48, octave_offset=-1)
	p.note(low, beat=0.0, velocity=(84, 96), duration=1.5)
	p.note(chord.root_note(48), beat=2.0, velocity=(74, 86), duration=1.5)


@composition.pattern(channel=ARP_CHANNEL, beats=4)
def chorus_arp (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Add upper chord arpeggiation during the chorus section."""

	if p.section is not None and p.section.name == "chorus":
		p.arpeggio(chord, root=69, count=4, beat=0.5, span=3.0, spacing=0.5, velocity=(58, 76), direction="low_to_high_and_back")


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
