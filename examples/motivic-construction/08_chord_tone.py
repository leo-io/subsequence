"""Didactic example 08 - ChordTone dynamic chord-relative resolution.

Demonstrates ``ChordTone(index_or_name, octave=0)`` resolving dynamically
against the active harmony using both 1-based integer indices and chord-tone
names (``"root"``, ``"third"``, ``"fifth"``, ``"seventh"``).

Paired with smooth voice-led chords and bass.

Renders 16 bars to ``08_chord_tone.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

ARP_CHANNEL = 1
CHORD_CHANNEL = 2
BASS_CHANNEL = 3

composition = subsequence.Composition(bpm=108, key="C", scale="major", seed=42)
composition.harmony(progression=["Cmaj7", "Am7", "Dm7", "G7"], cycle_beats=4)

BY_INDEX = subsequence.Motif.from_events(
	events=[
		subsequence.MotifEvent(beat=0.0, pitch=subsequence.ChordTone(1, octave=-1), velocity=94, duration=0.8),
		subsequence.MotifEvent(beat=1.0, pitch=subsequence.ChordTone(2), velocity=82, duration=0.8),
		subsequence.MotifEvent(beat=2.0, pitch=subsequence.ChordTone(3), velocity=88, duration=0.8),
		subsequence.MotifEvent(beat=3.0, pitch=subsequence.ChordTone(4, octave=1), velocity=92, duration=0.8),
	],
	length=4.0,
)
BY_NAME = subsequence.Motif.from_events(
	events=[
		subsequence.MotifEvent(beat=0.0, pitch=subsequence.ChordTone("root", octave=-1), velocity=94, duration=0.8),
		subsequence.MotifEvent(beat=1.0, pitch=subsequence.ChordTone("third"), velocity=82, duration=0.8),
		subsequence.MotifEvent(beat=2.0, pitch=subsequence.ChordTone("fifth"), velocity=88, duration=0.8),
		subsequence.MotifEvent(beat=3.0, pitch=subsequence.ChordTone("seventh", octave=1), velocity=92, duration=0.8),
	],
	length=4.0,
)


@composition.pattern(channel=ARP_CHANNEL, beats=4)
def chord_tone_arp (p: subsequence.PatternBuilder) -> None:

	"""Alternate index-based and name-based ChordTone motifs over harmony."""

	p.motif(BY_INDEX if p.cycle % 2 == 0 else BY_NAME, root=60)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain warm voice-led chords beneath the ChordTone arpeggio."""

	p.chord(chord, root=48, count=4, velocity=(50, 64), legato=0.9)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
