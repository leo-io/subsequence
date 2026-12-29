"""Didactic example 01 - Velocity tuples and uniform per-event ranges.

Compares constant integer velocity against narrow ``(78, 90)`` and broad
``(36, 122)`` uniform random tuples on identical chord-aware arpeggios,
framed by warm C-major harmony and bass.

Renders 16 bars to ``01_velocity_tuples.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CH_CONSTANT = 1
CH_NARROW = 2
CH_BROAD = 3
BASS_CHANNEL = 4

STEPS = [0, 2, 4, 6, 8, 10, 12, 14]

composition = subsequence.Composition(bpm=112, key="C", scale="major", seed=42)
composition.harmony(progression=["Cmaj7", "Am7", "Fmaj7", "G7"], cycle_beats=4)


@composition.pattern(channel=CH_CONSTANT, beats=4)
def constant_velocity (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Place chord-tone hits at a fixed velocity of 78."""

	p.sequence(steps=STEPS, pitches=chord.tones(root=60, count=4) * 2, durations=0.35, velocities=78)


@composition.pattern(channel=CH_NARROW, beats=4)
def narrow_tuple_velocity (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Add subtle dynamic breathing with the narrow tuple (74, 88)."""

	p.sequence(steps=STEPS, pitches=chord.tones(root=72, count=4) * 2, durations=0.35, velocities=(74, 88))


@composition.pattern(channel=CH_BROAD, beats=4)
def broad_tuple_velocity (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Highlight wide dynamic contrast using (40, 114)."""

	p.sequence(steps=STEPS, pitches=chord.tones(root=48, count=4) * 2, durations=0.35, velocities=(40, 114))


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
