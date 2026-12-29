"""Didactic example 07 - Progression.resolve relative-to-concrete mapping.

Demonstrates ``Progression.resolve(key, scale="ionian")`` across four tonal
contexts using a mixed template (``["I", "IV", "V", "Eb"]``): relative Roman
numerals adapt to each key and mode while the concrete ``"Eb"`` reference
stays fixed.

Four 4-bar sections move through C ionian, G ionian, C aeolian, and C dorian
with voice-led chords, bass, and an upper arpeggiated voice.

Renders 16 bars to ``07_progression_resolve.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
BASS_CHANNEL = 2
ARP_CHANNEL = 3

TEMPLATE = subsequence.progression(["I", "IV", "V", "Eb"], beats=4.0)
RESOLVED = (
	TEMPLATE.resolve(key="C", scale="ionian"),
	TEMPLATE.resolve(key=7, scale="ionian"),
	TEMPLATE.resolve(key="C", scale="aeolian"),
	TEMPLATE.resolve(key="C", scale="dorian"),
)
FULL_PROGRESSION = subsequence.Progression(
	tuple(span for prog in RESOLVED for span in prog.spans)
)

composition = subsequence.Composition(bpm=108, key="C", scale="ionian", seed=42)
composition.harmony(progression=FULL_PROGRESSION, cycle_beats=4)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Voice each modal resolution smoothly across the 16-bar journey."""

	p.strum(chord, root=60, count=4, spacing=0.04, direction="low_to_high", velocity=(66, 84), legato=0.9)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each resolved chord with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, velocity=(84, 96), duration=3.0)


@composition.pattern(channel=ARP_CHANNEL, beats=4)
def colour (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Highlight modal third and seventh colours with a quiet arpeggio."""

	if p.cycle % 2 == 1:
		p.arpeggio(chord, root=72, count=4, beat=1.0, span=2.5, spacing=0.5, velocity=(52, 70), direction="low_to_high_and_back")


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
