"""Didactic example 02 - su.csim contour similarity.

Demonstrates ``subsequence.sequence_utils.csim(a, b)`` (Marvin/Laprade CSIM)
measuring the fraction of pairwise order relations shared by two equal-length
melodic lines.

Each bar plays a contrasting three-note transformation against the reference
``[60, 67, 64]`` while mapping its similarity score to dynamic phrasing over
warm voice-led chords.

Renders 16 bars to ``02_su_csim.mid``.
"""

import pathlib
from typing import List, Sequence, Tuple

import subsequence
from subsequence import sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
CHORD_CHANNEL = 2
BASS_CHANNEL = 3

REFERENCE: List[int] = [60, 67, 64]
LINES: Tuple[Sequence[int], ...] = (
	REFERENCE,
	[65, 72, 69],
	[60, 64, 67],
	[72, 60, 66],
	[64, 67, 60],
	[60, 67, 67],
	[60, 64, 67],
	REFERENCE,
)
ONSETS: Tuple[float, ...] = (0.0, 1.0, 2.0)
DURATIONS: Tuple[float, ...] = (0.85, 0.85, 1.5)

composition = subsequence.Composition(bpm=108, key="C", scale="major", seed=42)
composition.harmony(progression=["Cmaj7", "Am7", "Fmaj7", "G7"], cycle_beats=4)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def similarity_lines (p: subsequence.PatternBuilder) -> None:

	"""Scale velocity brightness from su.csim() against the reference shape."""

	line = LINES[p.cycle % len(LINES)]
	score = su.csim(REFERENCE, line)
	base_vel = 62 + round(34 * score)

	for onset, duration, pitch in zip(ONSETS, DURATIONS, line):
		p.note(pitch, beat=onset, duration=duration, velocity=(base_vel - 6, base_vel + 6))


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain gentle harmony framing each contour comparison."""

	p.chord(chord, root=48, count=3, velocity=(46, 58), legato=0.92)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Ground each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.1, velocity=(78, 88))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
