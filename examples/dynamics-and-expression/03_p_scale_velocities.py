"""Didactic example 03 - p.scale_velocities step-dependent multipliers.

Demonstrates ``PatternBuilder.scale_velocities(factors, grid=None)`` applying
partial, full 16-step, and 8-step velocity multiplier lists (preserving
original step lookup even after ``swing()``) over D-minor harmony.

Renders 16 bars to ``03_p_scale_velocities.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CH_PARTIAL = 1
CH_FULL = 2
CH_GRID8 = 3
BASS_CHANNEL = 4

STEPS = list(range(16))
PARTIAL_FACTORS = [1.2, 0.5, 0.85, 0.5]
FULL_FACTORS = [
	1.2, 0.35, 1.0, 0.0,
	1.2, 0.35, 1.0, 0.5,
	1.2, 0.35, 1.0, 0.0,
	1.2, 0.35, 1.0, 0.7,
]
GRID8_FACTORS = [1.2, 0.4, 0.9, 0.5, 1.1, 0.3, 0.8, 0.0]

composition = subsequence.Composition(bpm=118, key="D", scale="minor", seed=42)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)


@composition.pattern(channel=CH_PARTIAL, beats=4)
def partial_factors (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Swing hits and scale only the first 4 steps; remaining steps stay 90."""

	p.sequence(steps=STEPS, pitches=chord.tones(root=62, count=4) * 4, durations=0.16, velocities=90)
	p.swing(percent=58.0, grid=0.25)
	p.scale_velocities(PARTIAL_FACTORS, grid=16)


@composition.pattern(channel=CH_FULL, beats=4)
def full_factors (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Apply a 16-step accent/mute mask across chord tones."""

	p.sequence(steps=STEPS, pitches=chord.tones(root=50, count=4) * 4, durations=0.16, velocities=96)
	p.scale_velocities(FULL_FACTORS, grid=16)


@composition.pattern(channel=CH_GRID8, beats=4)
def alternate_grid8 (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Map eighth-note hits onto an 8-step factor list via grid=8."""

	p.sequence(steps=[0, 2, 4, 6, 8, 10, 12, 14], pitches=chord.tones(root=74, count=4) * 2, durations=0.25, velocities=88)
	p.scale_velocities(GRID8_FACTORS, grid=8)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
