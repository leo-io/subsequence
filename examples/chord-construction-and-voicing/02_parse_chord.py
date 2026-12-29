"""Didactic example 02 - parse_chord: chord symbols into Chord objects.

Demonstrates ``subsequence.parse_chord(name)`` turning natural, sharp, flat,
extended and aliased chord symbols (such as ``F#m``, ``Bbmaj7``, ``Dm7b5``,
``E°7``, ``Asus4`` and ``C+``) into ``Chord`` objects.

Invalid symbols or slash bass spellings raise ``ValueError`` rather than being
silently misread. Eight parsed symbols form a harmonic progression voiced with
smooth automatic voice leading, paired with a bass line and arpeggiated halo.

Renders 16 bars to ``02_parse_chord.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
BASS_CHANNEL = 2
ARP_CHANNEL = 3

SYMBOLS = ["C", "F#m", "Bbmaj7", "Dm7b5", "G7", "E°7", "Asus4", "C+"]
PARSED_CHORDS = [subsequence.parse_chord(symbol) for symbol in SYMBOLS]
PROGRESSION = subsequence.Progression(
	tuple(subsequence.ChordSpan(chord, 4.0) for chord in PARSED_CHORDS)
)

composition = subsequence.Composition(bpm=96, key="C", scale="ionian", seed=2)
composition.harmony(progression=PROGRESSION, cycle_beats=4)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def harmony_pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Voice each parsed chord smoothly across the bar with dynamic touch."""

	if p.cycle < 8:
		p.chord(chord, root=60, count=4, velocity=(68, 86), legato=0.86)
	else:
		p.strum(chord, root=60, count=4, velocity=(70, 88), spacing=0.04, direction="low_to_high", legato=0.9)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Outline each parsed root with a warm bass pulse."""

	root = chord.bass_note(48, octave_offset=-1)
	p.note(root, beat=0.0, velocity=(88, 98), duration=2.2)
	p.note(chord.root_note(48), beat=2.5, velocity=(66, 78), duration=1.1)


@composition.pattern(channel=ARP_CHANNEL, beats=4)
def sparkle (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Echo the parsed chord's upper tones during the second pass."""

	if p.cycle >= 8:
		direction = "low_to_high_and_back" if p.cycle % 2 == 0 else "high_to_low"
		p.arpeggio(chord, root=72, count=4, beat=1.0, span=2.5, spacing=0.5, velocity=(54, 72), direction=direction)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
