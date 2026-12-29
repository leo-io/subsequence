"""Didactic example 03 - Motif.steps and Motif.hits grid/onset figures.

Demonstrates ``Motif.steps()`` (0-based grid indices multiplied by
``step_duration``) alongside ``Motif.hits()`` (single pitch at explicit beat
offsets), paired with warm voice-led chords and bass.

Renders 16 bars to ``03_motif_steps.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

STEPS_CHANNEL = 1
HITS_CHANNEL = 2
CHORD_CHANNEL = 3

composition = subsequence.Composition(bpm=120, key="C", scale="major", seed=42)
composition.harmony(style="functional_major", cycle_beats=4, key_pull=0.35)

M_STEPS = subsequence.Motif.steps(
	steps=[0, 3, 6, 12],
	pitches=60,
	velocities=(78, 96),
	durations=0.22,
	step_duration=0.25,
	length=4.0,
)
M_MELODIC = subsequence.Motif.steps(
	steps=[0, 3, 6, 12],
	pitches=[60, 64, 67, 72],
	velocities=[98, 78, 88, 74],
	durations=0.24,
	step_duration=0.25,
	length=4.0,
)
M_HALF = subsequence.Motif.steps(
	steps=[0, 3, 6, 12],
	pitches=67,
	velocities=(74, 90),
	durations=0.35,
	step_duration=0.5,
	length=8.0,
)
M_HITS = subsequence.Motif.hits(
	pitch=55,
	beats=[0.0, 0.75, 1.5, 3.0],
	velocities=(76, 92),
	durations=0.22,
	length=4.0,
)


@composition.pattern(channel=STEPS_CHANNEL, beats=4)
def steps_part (p: subsequence.PatternBuilder) -> None:

	"""Cycle single-pitch, melodic, and stretched step-duration figures."""

	phase = p.cycle % 4
	if phase == 0:
		p.motif(M_STEPS)
	elif phase == 1:
		p.motif(M_MELODIC)
	elif phase == 2:
		p.motif(M_HALF.slice(0.0, 4.0))
	else:
		p.motif(M_HALF.slice(4.0, 8.0))


@composition.pattern(channel=HITS_CHANNEL, beats=4)
def hits_part (p: subsequence.PatternBuilder) -> None:

	"""Layer the matching Motif.hits() pulse an octave below."""

	p.motif(M_HITS)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain quiet chords beneath the rhythmic cells."""

	p.chord(chord, root=48, count=3, velocity=(48, 60), legato=0.9)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
