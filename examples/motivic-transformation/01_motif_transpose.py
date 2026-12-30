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

DEGREE_SOURCE = subsequence.Motif.generate(
	rhythm=[0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5],
	length=4.0,
	scale="major",
	contour="arch",
	velocities=[94, 76, 82, 90, 86, 74, 78, 72],
	durations=[0.4, 0.35, 0.4, 0.45, 0.4, 0.35, 0.4, 0.4],
	seed=42,
)
MIDI_SOURCE = subsequence.Motif.generate(
	rhythm=[0.0, 0.5, 1.0, 2.0, 2.5, 3.0],
	length=4.0,
	scale=subsequence.scale_notes("C", "major", low=48, high=60),
	contour="arch",
	velocities=[92, 72, 84, 90, 76, 80],
	durations=[0.4, 0.4, 0.8, 0.4, 0.4, 0.8],
	seed=43,
)

DEGREE_CYCLE = [DEGREE_SOURCE, DEGREE_SOURCE.transpose(steps=2), DEGREE_SOURCE, DEGREE_SOURCE.transpose(steps=-3)]
MIDI_CYCLE = [MIDI_SOURCE, MIDI_SOURCE.transpose(semitones=7), MIDI_SOURCE, MIDI_SOURCE.transpose(semitones=-5)]


@composition.pattern(channel=DEGREE_CHANNEL, beats=4)
def degree_line (p):

	"""Cycle source, +2 steps, source, and -3 steps with fit=0.0."""

	p.motif(DEGREE_CYCLE[p.cycle % 4], root=60, fit=0.0)


@composition.pattern(channel=MIDI_CHANNEL, beats=4)
def midi_line (p):

	"""Cycle source, +7 semitones, source, and -5 semitones."""

	p.motif(MIDI_CYCLE[p.cycle % 4], fit=0.0)


@composition.pattern(channel=PAD_CHANNEL, beats=4, voice_leading=True)
def pad (p, chord):

	"""Sustain gentle harmony framing both transposition modes."""

	p.strum(chord, root=48, count=4, spacing=0.06, direction="high_to_low", velocity=(44, 56), legato=0.88)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
