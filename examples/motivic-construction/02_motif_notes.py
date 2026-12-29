"""Didactic example 02 - Motif.notes absolute MIDI pitch motifs.

Demonstrates ``Motif.notes()`` storing absolute MIDI integers (and ``None``
rests) that stay invariant under ``root``, ``key``, and ``scale`` changes
unless ``fit`` is explicitly passed to snap strong beats to chord tones.

Renders 16 bars to ``02_motif_notes.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
REFERENCE_CHANNEL = 2
BASS_CHANNEL = 3

composition = subsequence.Composition(bpm=112, key="C", scale="major", seed=42)
composition.harmony(style="functional_major", cycle_beats=4, key_pull=0.35)

SCALAR_MOTIF = subsequence.Motif.notes(
	notes=[60, 64, None, 67],
	beats=[0.0, 0.75, 1.5, 2.5],
	velocities=(78, 96),
	durations=0.5,
	length=4.0,
)
PARALLEL_MOTIF = subsequence.Motif.notes(
	notes=[60, 64, None, 67],
	beats=[0.0, 0.75, 1.5, 2.5],
	velocities=[102, 76, 88, 94],
	durations=[0.6, 0.35, 0.5, 0.75],
	probabilities=[1.0, 0.85, 1.0, 1.0],
	length=4.0,
)
PAD_MOTIF = subsequence.Motif.notes(notes=[48, 55], beats=[0.0, 2.0], velocities=(52, 66), durations=1.8, length=4.0)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def absolute_lead (p: subsequence.PatternBuilder) -> None:

	"""Show root invariance for Motif.notes(), contrasting with fit=1.0."""

	phase = p.cycle % 4
	if phase == 0:
		p.motif(SCALAR_MOTIF, root=48)
	elif phase == 1:
		p.motif(SCALAR_MOTIF, root=72)
	elif phase == 2:
		p.motif(PARALLEL_MOTIF, root=60)
	else:
		p.motif(SCALAR_MOTIF, root=60, fit=1.0)


@composition.pattern(channel=REFERENCE_CHANNEL, beats=4)
def reference_pad (p: subsequence.PatternBuilder) -> None:

	"""Hold an absolute C3-G3 reference dyad underneath."""

	p.motif(PAD_MOTIF)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Provide a gentle moving bass beneath the absolute motif."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(74, 86))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
