"""Didactic example 03 - Motif.steps and Motif.hits grid/onset figures.

Focuses exclusively on ``Motif.steps()`` and ``Motif.hits()``:

- ``Motif.steps(steps, pitches, velocities=100, durations=0.1,
  probabilities=1.0, step_duration=0.25, length=None)``: Places events at
  0-based grid indices multiplied by ``step_duration``. Note: in the real API,
  ``pitches`` must be a scalar or a parallel list matching ``len(steps)``; a
  shorter list raises ``ValueError`` rather than cycling.
- ``Motif.hits(pitch, beats, length=None, velocities=100, durations=0.1,
  probabilities=1.0)``: Places a single pitch at explicit beat floats.

Renders 16 bars to ``03_motif_steps.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

STEPS_CHANNEL = 1
HITS_CHANNEL = 2

composition = subsequence.Composition(bpm=120, key="C", scale="major", seed=42)
composition.harmony(style="pop_major", cycle_beats=4, key_pull=0.35)

# Identical onsets (0.0, 0.75, 1.5, 3.0) via steps and hits.
m_steps = subsequence.Motif.steps(
	steps=[0, 3, 6, 12],
	pitches=60,
	velocities=96,
	durations=0.2,
	step_duration=0.25,
	length=4.0,
)
m_hits = subsequence.Motif.hits(
	pitch=60,
	beats=[0.0, 0.75, 1.5, 3.0],
	velocities=96,
	durations=0.2,
	length=4.0,
)
assert m_steps.onsets() == m_hits.onsets()
assert m_steps.onsets() == [0.0, 0.75, 1.5, 3.0]

# Double step_duration=0.5 so onsets double linearly.
m_steps_half = subsequence.Motif.steps(
	steps=[0, 3, 6, 12],
	pitches=60,
	velocities=92,
	durations=0.35,
	step_duration=0.5,
	length=8.0,
)
assert m_steps_half.onsets() == [0.0, 1.5, 3.0, 6.0]

# In the real API, a pitches list shorter than steps raises ValueError.
try:
	subsequence.Motif.steps(steps=[0, 3, 6, 12], pitches=[60, 64, 67], step_duration=0.25, length=4.0)
except ValueError:
	pass
else:
	raise AssertionError("Motif.steps must reject a shorter parallel pitches list")

# Matching parallel pitch list (cycling manually to match len(steps) == 4).
m_cycling = subsequence.Motif.steps(
	steps=[0, 3, 6, 12],
	pitches=[60, 64, 67, 60],
	velocities=[100, 82, 90, 76],
	durations=0.2,
	step_duration=0.25,
	length=4.0,
)
assert [event.pitch for event in m_cycling.events] == [60, 64, 67, 60]


@composition.pattern(channel=STEPS_CHANNEL, beats=4)
def steps_part (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Alternate single-pitch steps, cycling pitches, and doubled step_duration."""

	_ = chord
	phase = p.cycle % 4

	if phase == 0:
		p.motif(m_steps)
	elif phase == 1:
		p.motif(m_cycling)
	elif phase == 2:
		p.motif(m_steps_half.slice(0.0, 4.0))
	else:
		p.motif(m_steps_half.slice(4.0, 8.0))


@composition.pattern(channel=HITS_CHANNEL, beats=4)
def hits_part (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Place the equivalent Motif.hits figure on a separate channel."""

	_ = chord
	p.motif(m_hits)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
