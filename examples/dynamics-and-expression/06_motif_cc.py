"""Didactic example 06 - Motif.cc, cc_ramp, pitch_bend and pitch_bend_ramp.

Demonstrates immutable expressive control motifs combined with note motifs via
``&`` and placed using ``p.motif(..., resolution=...)``:

- ``Motif.cc(control, values, beats, length=None, probabilities=1.0)``:
  Discrete CC writes at exact beat positions.
- ``Motif.cc_ramp(control, start, end, beat_start=0.0, beat_end=None, shape="linear", length=None, probability=1.0)``:
  Continuous CC sweep comparing ``linear`` vs ``ease_in_out`` shapes.
- ``Motif.pitch_bend(values, beats, length=None, probabilities=1.0)``:
  Discrete normalised pitch-bend writes in ``[-1.0, 1.0]``.
- ``Motif.pitch_bend_ramp(start, end, beat_start=0.0, beat_end=None, shape="linear", length=None, probability=1.0)``:
  Continuous pitch-bend sweep from ``-1.0`` to ``1.0``.

Pure control motifs carry zero note events; ``resolution`` on ``p.motif()``
governs emitted step density for ramps.

Renders 16 bars to ``06_motif_cc.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CH_CC = 1
CH_PITCH_BEND = 2

composition = subsequence.Composition(bpm=108, key="C", scale="minor", seed=42)

# Pure note motif to pair with expressive control motifs via `&`.
note_motif = subsequence.Motif.notes(
	notes=[60, 63, 67, 70],
	beats=[0.0, 1.0, 2.0, 3.0],
	durations=0.75,
	velocities=88,
	length=4.0,
)

# Discrete CC 74 (filter cutoff) writes.
cc_discrete = subsequence.Motif.cc(
	control=74,
	values=[30, 70, 110, 50],
	beats=[0.0, 1.0, 2.0, 3.0],
	length=4.0,
	probabilities=1.0,
)

# CC ramps comparing linear vs ease_in_out and probability 1.0 vs 0.5.
cc_ramp_linear = subsequence.Motif.cc_ramp(
	control=74,
	start=20,
	end=120,
	beat_start=0.0,
	beat_end=4.0,
	shape="linear",
	length=4.0,
	probability=1.0,
)
cc_ramp_eased = subsequence.Motif.cc_ramp(
	control=74,
	start=20,
	end=120,
	beat_start=0.5,
	beat_end=3.5,
	shape="ease_in_out",
	length=4.0,
	probability=0.5,
)

# Discrete pitch-bend writes (-1.0..1.0).
pb_discrete = subsequence.Motif.pitch_bend(
	values=[-0.5, 0.0, 0.5],
	beats=[0.0, 1.5, 3.0],
	length=4.0,
	probabilities=1.0,
)

# Continuous pitch-bend ramp (-1.0..1.0).
pb_ramp = subsequence.Motif.pitch_bend_ramp(
	start=-1.0,
	end=1.0,
	beat_start=0.0,
	beat_end=4.0,
	shape="s_curve",
	length=4.0,
	probability=1.0,
)

assert len(cc_discrete.events) == 0
assert len(cc_ramp_linear.events) == 0
assert len(pb_discrete.events) == 0
assert len(pb_ramp.events) == 0


@composition.pattern(channel=CH_CC, beats=4)
def cc_expression (p: subsequence.PatternBuilder) -> None:

	"""Alternate discrete CC, linear CC ramp, and probabilistic eased CC ramp."""

	phase = p.cycle % 3

	if phase == 0:
		combined = note_motif & cc_discrete
	elif phase == 1:
		combined = note_motif & cc_ramp_linear
	else:
		combined = note_motif & cc_ramp_eased

	p.motif(combined, resolution=16)


@composition.pattern(channel=CH_PITCH_BEND, beats=4)
def pb_expression (p: subsequence.PatternBuilder) -> None:

	"""Alternate discrete pitch bend and s_curve pitch-bend ramp."""

	if p.cycle % 2 == 0:
		combined = note_motif & pb_discrete
	else:
		combined = note_motif & pb_ramp

	p.motif(combined, resolution=16)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
