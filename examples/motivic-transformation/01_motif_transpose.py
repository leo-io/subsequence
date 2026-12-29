"""Didactic example 01 - Motif.transpose diatonic and chromatic transposition.

Demonstrates ``Motif.transpose(steps=...)`` for diatonic transposition of
``Degree`` motifs and ``Motif.transpose(semitones=...)`` for chromatic
transposition of absolute MIDI motifs, preserving beats, durations, and
velocities.

Renders 16 bars to ``01_motif_transpose.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

DEGREE_CHANNEL = 1
MIDI_CHANNEL = 2
PAD_CHANNEL = 3

composition = subsequence.Composition(bpm=116, key="C", scale="major", seed=42)
composition.harmony(style="functional_major", cycle_beats=4, key_pull=0.25)

DEGREE_SOURCE = subsequence.Motif.degrees(
	[1, 3, 4, 5, 6, 5, 3, 2],
	beats=[0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5],
	velocities=[94, 76, 82, 90, 86, 74, 78, 72],
	durations=[0.4, 0.35, 0.4, 0.45, 0.4, 0.35, 0.4, 0.4],
	length=4.0,
)
MIDI_SOURCE = subsequence.Motif.notes(
	[48, 52, 55, 57, 55, 52],
	beats=[0.0, 0.5, 1.0, 2.0, 2.5, 3.0],
	velocities=[92, 72, 84, 90, 76, 80],
	durations=[0.4, 0.4, 0.8, 0.4, 0.4, 0.8],
	length=4.0,
)

DEGREE_CYCLE = [DEGREE_SOURCE, DEGREE_SOURCE.transpose(steps=2), DEGREE_SOURCE, DEGREE_SOURCE.transpose(steps=-3)]
MIDI_CYCLE = [MIDI_SOURCE, MIDI_SOURCE.transpose(semitones=7), MIDI_SOURCE, MIDI_SOURCE.transpose(semitones=-5)]


@composition.pattern(channel=DEGREE_CHANNEL, beats=4)
def degree_line (p: subsequence.PatternBuilder) -> None:

	"""Cycle source, +2 steps, source, and -3 steps with fit=0.0."""

	p.motif(DEGREE_CYCLE[p.cycle % 4], root=60, fit=0.0)


@composition.pattern(channel=MIDI_CHANNEL, beats=4)
def midi_line (p: subsequence.PatternBuilder) -> None:

	"""Cycle source, +7 semitones, source, and -5 semitones."""

	p.motif(MIDI_CYCLE[p.cycle % 4], fit=0.0)


@composition.pattern(channel=PAD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain gentle harmony framing both transposition modes."""

	p.chord(chord, root=48, count=3, velocity=(46, 58), legato=0.92)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
