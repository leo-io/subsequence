"""Didactic example 02 - Motif.invert melodic inversion around a pivot.

Focuses on ``Motif.invert()`` and its single parameter:

- ``pivot: Optional[Union[int, Degree]] = None``:
  - When ``None``, mirrors pitches around the first pitched note's own pitch
    (so the first note stays fixed).
  - When supplied explicitly, must match the motif's pitch domain: a
    ``Degree`` (or scale step ``int``) for degree motifs, or a MIDI note
    ``int`` for absolute MIDI motifs.

Double inversion around the same pivot is an involution:
``m.invert(p).invert(p) == m``. Drum motifs raise ``TypeError``.

Renders 16 bars to ``02_motif_invert.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

DEGREE_CHANNEL = 1
MIDI_CHANNEL = 2

composition = subsequence.Composition(bpm=112, key="D", scale="dorian", seed=42)
composition.harmony(style="dorian_minor", cycle_beats=4, key_pull=0.25)

degree_source = subsequence.Motif.degrees(
	[1, 3, 5, 4, 2, 6, 5, 1],
	beats=[0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5],
	velocities=[94, 78, 88, 76, 82, 92, 80, 90],
	durations=0.42,
	length=4.0,
)
original_degree_events = degree_source.events

degree_inv_default = degree_source.invert()
degree_pivot = subsequence.Degree(3)
degree_inv_pivot = degree_source.invert(pivot=degree_pivot)

assert degree_source.events == original_degree_events
assert degree_inv_default.invert() == degree_source
assert degree_inv_pivot.invert(pivot=degree_pivot) == degree_source

midi_source = subsequence.Motif.notes(
	[62, 65, 69, 67, 64, 70],
	beats=[0.0, 0.5, 1.0, 2.0, 2.5, 3.0],
	velocities=[92, 76, 88, 82, 74, 90],
	durations=[0.4, 0.4, 0.85, 0.4, 0.4, 0.85],
	length=4.0,
)
original_midi_events = midi_source.events

midi_inv_default = midi_source.invert()
midi_pivot = 64
midi_inv_pivot = midi_source.invert(pivot=midi_pivot)

assert midi_source.events == original_midi_events
assert midi_inv_default.invert() == midi_source
assert midi_inv_pivot.invert(pivot=midi_pivot) == midi_source

# Drum motifs cannot be inverted and must raise loudly.
drum_motif = subsequence.Motif.hits("snare", [0.0, 1.5, 3.0], length=4.0)
try:
	drum_motif.invert()
except TypeError:
	pass
else:
	raise AssertionError("Expected drum_motif.invert() to raise TypeError")

degree_cycle = [degree_source, degree_inv_default, degree_source, degree_inv_pivot]
midi_cycle = [midi_source, midi_inv_default, midi_source, midi_inv_pivot]


@composition.pattern(channel=DEGREE_CHANNEL, beats=4)
def degree_line (p: subsequence.PatternBuilder) -> None:

	"""Cycle source, default-pivot inversion, source, and Degree(3)-pivot inversion."""

	p.motif(degree_cycle[p.cycle % 4], root=62, fit=0.0)


@composition.pattern(channel=MIDI_CHANNEL, beats=4)
def midi_line (p: subsequence.PatternBuilder) -> None:

	"""Cycle source, default-pivot inversion, source, and MIDI 64-pivot inversion."""

	p.motif(midi_cycle[p.cycle % 4], fit=0.0)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
