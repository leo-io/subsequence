"""Didactic example 02 - Tymoczko taxicab voice-leading distance (su.vl_distance).

Demonstrates ``subsequence.sequence_utils.vl_distance(source, target,
pitch_classes=True)`` measuring voice-leading travel between consecutive
chords in both pitch-class space (mod 12, circular shortest path) and literal
MIDI semitone space (``pitch_classes=False``).

A live voice-led pad steps through a rich progression while a second channel
uses ``su.vl_distance()`` to shape the dynamics and brightness of an upper
echo - smaller distances ring softly, wider leaps bloom louder.

Renders 16 bars to ``02_su_vl_distance.mid``.
"""

import pathlib

import subsequence
from subsequence import sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
BASS_CHANNEL = 2
ECHO_CHANNEL = 3

PROGRESSION = subsequence.progression(["Cmaj7", "Am7", "Fmaj7", "D7", "G7", "Em7", "Dm7", "G7"], beats=4)

composition = subsequence.Composition(bpm=92, key="C", scale="major", seed=7)
composition.harmony(progression=PROGRESSION, cycle_beats=4)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain warm voice-led chords through the 8-bar harmonic loop."""

	p.chord(chord, root=60, count=4, velocity=(64, 80), legato=0.9)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each chord root with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, velocity=(82, 94), duration=2.9)


@composition.pattern(channel=ECHO_CHANNEL, beats=4)
def distance_echo (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Compare pitch classes for eight bars, then absolute pitches for eight."""

	current = chord.tones(root=60, count=4)
	previous = p.memory.get("last")
	p.memory["last"] = current

	distance = su.vl_distance(previous, current, pitch_classes=p.cycle < 8) if previous else 2
	base_vel = min(100, 56 + distance * 4)
	direction = "low_to_high_and_back" if distance >= 3 else "low_to_high"
	p.arpeggio(chord, root=72, count=3, beat=1.0, span=2.5, spacing=0.5, velocity=(base_vel - 8, base_vel), direction=direction)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
