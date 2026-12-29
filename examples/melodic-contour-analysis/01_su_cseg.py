"""Didactic example 01 - su.cseg ordinal contour segments.

Demonstrates ``subsequence.sequence_utils.cseg(pitches)`` (Morris's CSEG),
mapping pitch lines to dense 0-based ordinal ranks independent of exact pitch
height or interval size.

Four sections render the original contour, its transposition (+5), inversion,
and tied-pitch variant over a gentle bass anchor and voice-led chords.

Renders 16 bars to ``01_su_cseg.mid``.
"""

import pathlib
from typing import List, Sequence, Tuple

import subsequence
from subsequence import sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
CHORD_CHANNEL = 2
BASS_CHANNEL = 3

ONSETS: Tuple[float, ...] = (0.0, 0.75, 1.5, 2.25, 3.0)
DURATIONS: Tuple[float, ...] = (0.65, 0.65, 0.65, 0.65, 0.85)

ORIGINAL: List[int] = [60, 67, 64, 69, 62]
TRANSPOSED: List[int] = [pitch + 5 for pitch in ORIGINAL]
INVERTED: List[int] = [120 - pitch for pitch in ORIGINAL]
TIED: List[int] = [60, 67, 64, 64, 69]

CONTOURS: Tuple[Tuple[str, Sequence[int]], ...] = (
	("original", ORIGINAL),
	("transposed", TRANSPOSED),
	("inverted", INVERTED),
	("tied", TIED),
)

composition = subsequence.Composition(bpm=108, key="C", scale="major", seed=42)
composition.form([subsequence.Section(name, bars=4) for name, _ in CONTOURS], loop=True)
composition.harmony(progression=["Cmaj7", "Am7", "Fmaj7", "G7"], cycle_beats=4)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def contour_lines (p: subsequence.PatternBuilder) -> None:

	"""Highlight contour rank height via velocity using su.cseg()."""

	sec_name = p.section.name if p.section is not None else "original"
	pitches = next(line for name, line in CONTOURS if name == sec_name)
	ranks = su.cseg(pitches)
	max_rank = max(ranks) if ranks else 1

	for onset, duration, pitch, rank in zip(ONSETS, DURATIONS, pitches, ranks):
		vel = 68 + round(28 * (rank / max(1, max_rank)))
		p.note(pitch, beat=onset, duration=duration, velocity=(vel - 5, vel + 5))


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain warm harmony beneath each contour transformation."""

	p.chord(chord, root=48, count=3, velocity=(48, 60), legato=0.92)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.1, velocity=(76, 88))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
