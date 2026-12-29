"""Didactic example 02 - p.velocity_shape (van der Corput distribution).

Demonstrates ``PatternBuilder.velocity_shape(low, high)`` distributing
velocities deterministically via the base-2 van der Corput low-discrepancy
sequence across two contrasting ranges over C-major harmony and bass.

Renders 16 bars to ``02_p_velocity_shape.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CH_WIDE = 1
CH_SOFT = 2
BASS_CHANNEL = 3

STEPS = list(range(16))

composition = subsequence.Composition(bpm=114, key="C", scale="major", seed=42)
composition.harmony(progression=["Cmaj7", "Am7", "Fmaj7", "G7"], cycle_beats=4)


@composition.pattern(channel=CH_WIDE, beats=4)
def shaped_default_range (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Place 16 chord-tone hits and shape velocities across [64, 120]."""

	tones = chord.tones(root=60, count=4) * 4
	p.sequence(steps=STEPS, pitches=tones, durations=0.18, velocities=100)
	p.velocity_shape(64, 120)


@composition.pattern(channel=CH_SOFT, beats=4)
def shaped_soft_range (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Layer a softer van der Corput curve across [34, 88]."""

	tones = chord.tones(root=72, count=4) * 4
	p.sequence(steps=STEPS, pitches=tones, durations=0.18, velocities=100)
	p.velocity_shape(34, 88)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
