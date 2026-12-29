"""Didactic example 03 - su.offbeatness Toussaint's coprime onset count.

Demonstrates ``subsequence.sequence_utils.offbeatness(onsets, grid)`` stepping
from 0 to 1 to 4 coprime onsets on ``grid=16`` over C-minor harmony and a
soft quarter-note reference pulse.

Renders 8 bars to ``03_su_offbeatness.mid``.
"""

import pathlib

import subsequence
from subsequence import sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

GRID = 16
ON_GRID = [0, 4, 8, 12]
ONE_OFFBEAT = [0, 5, 8, 12]
ALL_OFFBEAT = [1, 3, 5, 7]

composition = subsequence.Composition(bpm=112, key="C", scale="minor", seed=42)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)


@composition.pattern(channel=1, beats=4)
def offbeat_contrast (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Step through 0, 1, and 4 coprime onsets on active chord tones."""

	if p.cycle < 2:
		active = ON_GRID
	elif p.cycle < 5:
		active = ONE_OFFBEAT
	else:
		active = ALL_OFFBEAT

	score = su.offbeatness(active, GRID)
	vel = 72 + score * 6
	tones = chord.tones(root=60, count=4)
	p.sequence(active, tones, grid=GRID, velocity=(vel - 5, vel + 5), durations=0.28)


@composition.pattern(channel=2, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(78, 90))


@composition.pattern(channel=10, beats=4)
def pulse_guide (p: subsequence.PatternBuilder) -> None:

	"""Soft quarter-note click marking the even grid."""

	p.hit_steps(42, ON_GRID, grid=GRID, velocity=(48, 60), duration=0.1)


if __name__ == "__main__":

	composition.render(bars=8, filename=OUTPUT_MIDI, split_channels=False)
