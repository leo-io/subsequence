"""Didactic example 01 - Motif.transpose diatonic and chromatic transposition.

Focuses on ``Motif.transpose()`` and its two mutually exclusive unit keywords:

- ``steps: Optional[int] = None``: Transposes ``Degree`` motifs diatonically
  by scale steps (e.g. ``steps=+2``, ``steps=-3``). Raises ``TypeError`` on
  absolute MIDI or drum content.
- ``semitones: Optional[int] = None``: Transposes absolute MIDI motifs (and
  ``Degree`` motifs via ``chroma``) chromatically by exact semitones (e.g.
  ``semitones=+7``, ``semitones=-5``). Raises ``TypeError`` on drum content.

The source motifs remain immutable, and onset beats, durations, and velocities
are preserved identically across every transposition. Degree motifs are placed
with ``fit=0.0`` so diatonic transposition is audible verbatim.

Renders 16 bars to ``01_motif_transpose.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

DEGREE_CHANNEL = 1
MIDI_CHANNEL = 2

composition = subsequence.Composition(bpm=116, key="C", scale="major", seed=42)
composition.harmony(style="functional_major", cycle_beats=4, key_pull=0.25)

degree_source = subsequence.Motif.degrees(
	[1, 3, 4, 5, 6, 5, 3, 2],
	beats=[0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5],
	velocities=[96, 78, 84, 92, 88, 76, 80, 74],
	durations=[0.4, 0.35, 0.4, 0.45, 0.4, 0.35, 0.4, 0.4],
	length=4.0,
)
original_degree_events = degree_source.events

degree_up = degree_source.transpose(steps=2)
degree_down = degree_source.transpose(steps=-3)

assert degree_source.events == original_degree_events
for src, dst in zip(degree_source.events, degree_up.events):
	assert (src.beat, src.duration, src.velocity) == (dst.beat, dst.duration, dst.velocity)
for src, dst in zip(degree_source.events, degree_down.events):
	assert (src.beat, src.duration, src.velocity) == (dst.beat, dst.duration, dst.velocity)

midi_source = subsequence.Motif.notes(
	[48, 52, 55, 57, 55, 52],
	beats=[0.0, 0.5, 1.0, 2.0, 2.5, 3.0],
	velocities=[98, 74, 86, 94, 78, 82],
	durations=[0.4, 0.4, 0.8, 0.4, 0.4, 0.8],
	length=4.0,
)
original_midi_events = midi_source.events

midi_up = midi_source.transpose(semitones=7)
midi_down = midi_source.transpose(semitones=-5)

assert midi_source.events == original_midi_events
for src, dst in zip(midi_source.events, midi_up.events):
	assert (src.beat, src.duration, src.velocity) == (dst.beat, dst.duration, dst.velocity)
	assert isinstance(src.pitch, int) and isinstance(dst.pitch, int)
	assert dst.pitch == src.pitch + 7
for src, dst in zip(midi_source.events, midi_down.events):
	assert (src.beat, src.duration, src.velocity) == (dst.beat, dst.duration, dst.velocity)
	assert isinstance(src.pitch, int) and isinstance(dst.pitch, int)
	assert dst.pitch == src.pitch - 5

degree_cycle = [degree_source, degree_up, degree_source, degree_down]
midi_cycle = [midi_source, midi_up, midi_source, midi_down]


@composition.pattern(channel=DEGREE_CHANNEL, beats=4)
def degree_line (p: subsequence.PatternBuilder) -> None:

	"""Cycle source, +2 steps, source, and -3 steps with fit=0.0."""

	p.motif(degree_cycle[p.cycle % 4], root=60, fit=0.0)


@composition.pattern(channel=MIDI_CHANNEL, beats=4)
def midi_line (p: subsequence.PatternBuilder) -> None:

	"""Cycle source, +7 semitones, source, and -5 semitones."""

	p.motif(midi_cycle[p.cycle % 4], fit=0.0)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
