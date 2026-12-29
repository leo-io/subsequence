"""Didactic example 09 - Approach half-step leading-tone targets.

Demonstrates ``Approach(target)`` approaching an absolute MIDI target, a
``Degree`` target, and an upcoming ``ChordTone("root")`` target across the bar
boundary, framed by voice-led chords and bass.

Renders 16 bars to ``09_approach.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
CHORD_CHANNEL = 2
BASS_CHANNEL = 3

composition = subsequence.Composition(bpm=108, key="C", scale="major", seed=42)
composition.harmony(style="functional_major", cycle_beats=4, key_pull=0.35)

APPROACH_MOTIF = subsequence.Motif.from_events(
	events=[
		subsequence.MotifEvent(beat=0.0, pitch=subsequence.Approach(64), velocity=74, duration=0.4),
		subsequence.MotifEvent(beat=0.5, pitch=64, velocity=94, duration=0.8),
		subsequence.MotifEvent(beat=1.5, pitch=subsequence.Approach(subsequence.Degree(5)), velocity=76, duration=0.4),
		subsequence.MotifEvent(beat=2.0, pitch=subsequence.Degree(5), velocity=94, duration=0.8),
		subsequence.MotifEvent(beat=3.5, pitch=subsequence.Approach(subsequence.ChordTone("root")), velocity=80, duration=0.4),
	],
	length=4.0,
)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def approach_lead (p: subsequence.PatternBuilder) -> None:

	"""Place the three half-step Approach gestures over live harmony."""

	p.motif(APPROACH_MOTIF, root=60)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain warm chords so each chromatic approach resolves clearly."""

	p.strum(chord, root=48, count=4, spacing=0.04, direction="low_to_high", velocity=(52, 66), legato=0.92)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.1, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
