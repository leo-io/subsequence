"""Didactic example 02 - Motif.invert melodic inversion around a pivot.

Demonstrates ``Motif.invert(pivot=None)`` mirroring both ``Degree`` and
absolute MIDI motifs around either the first pitched note or an explicit
pivot matching the motif's pitch domain.

Renders 16 bars to ``02_motif_invert.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

DEGREE_CHANNEL = 1
MIDI_CHANNEL = 2
PAD_CHANNEL = 3

composition = subsequence.Composition(bpm=112, key="D", scale="dorian", seed=42)
composition.harmony(style="dorian_minor", cycle_beats=4, key_pull=0.25)

DEGREE_SOURCE = subsequence.Motif.degrees(
	[1, 3, 5, 4, 2, 6, 5, 1],
	beats=[0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5],
	velocities=[92, 76, 86, 74, 80, 90, 78, 88],
	durations=0.42,
	length=4.0,
)
MIDI_SOURCE = subsequence.Motif.notes(
	[62, 65, 69, 67, 64, 70],
	beats=[0.0, 0.5, 1.0, 2.0, 2.5, 3.0],
	velocities=[90, 74, 86, 80, 72, 88],
	durations=[0.4, 0.4, 0.85, 0.4, 0.4, 0.85],
	length=4.0,
)

DEGREE_CYCLE = [DEGREE_SOURCE, DEGREE_SOURCE.invert(), DEGREE_SOURCE, DEGREE_SOURCE.invert(pivot=subsequence.Degree(3))]
MIDI_CYCLE = [MIDI_SOURCE, MIDI_SOURCE.invert(), MIDI_SOURCE, MIDI_SOURCE.invert(pivot=64)]


@composition.pattern(channel=DEGREE_CHANNEL, beats=4)
def degree_line (p: subsequence.PatternBuilder) -> None:

	"""Cycle source, default-pivot inversion, source, and Degree(3) inversion."""

	p.motif(DEGREE_CYCLE[p.cycle % 4], root=62, fit=0.0)


@composition.pattern(channel=MIDI_CHANNEL, beats=4)
def midi_line (p: subsequence.PatternBuilder) -> None:

	"""Cycle source, default-pivot inversion, source, and MIDI 64 inversion."""

	p.motif(MIDI_CYCLE[p.cycle % 4], fit=0.0)


@composition.pattern(channel=PAD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain gentle D-dorian harmony beneath both inverted lines."""

	p.chord(chord, root=48, count=3, velocity=(46, 58), legato=0.92)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
