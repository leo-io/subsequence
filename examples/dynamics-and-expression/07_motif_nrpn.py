"""Didactic example 07 - Motif.nrpn, nrpn_ramp, rpn, rpn_ramp, osc and osc_ramp.

Demonstrates three matched pairs (discrete write + ramp targeting the same
parameter or address) using immutable control motifs:

1. ``Motif.nrpn`` (defaults to ``fine=False``, 7-bit 0..127) vs
   ``Motif.nrpn_ramp`` (defaults to ``fine=True``, 14-bit 0..16383), with
   ``null_reset=True`` vs ``null_reset=False``.
2. ``Motif.rpn`` / ``Motif.rpn_ramp`` using both the named RPN
   ``"pitch_bend_sensitivity"`` and numeric address ``0``.
3. ``Motif.osc`` / ``Motif.osc_ramp`` targeting ``"/synth/cutoff"`` (float
   endpoints only on ``osc_ramp``).

Renders 16 bars to ``07_motif_nrpn.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CH_NRPN = 1
CH_RPN = 2
CH_OSC = 3

composition = subsequence.Composition(bpm=110, key="C", scale="major", seed=42)

note_motif = subsequence.Motif.notes(
	notes=[60, 64, 67, 72],
	beats=[0.0, 1.0, 2.0, 3.0],
	durations=0.6,
	velocities=84,
	length=4.0,
)

# 1. NRPN: fine=False (7-bit) discrete vs fine=True (14-bit) ramp.
nrpn_discrete = subsequence.Motif.nrpn(
	parameter=1,
	values=[32, 64, 96, 120],
	beats=[0.0, 1.0, 2.0, 3.0],
	fine=False,
	null_reset=True,
	length=4.0,
	probabilities=1.0,
)
nrpn_ramp = subsequence.Motif.nrpn_ramp(
	parameter=1,
	start=0,
	end=16383,
	beat_start=0.0,
	beat_end=4.0,
	shape="ease_in_out",
	fine=True,
	null_reset=False,
	length=4.0,
	probability=1.0,
)

# 2. RPN: named parameter and numeric address.
rpn_named = subsequence.Motif.rpn(
	parameter="pitch_bend_sensitivity",
	values=[2, 7, 12],
	beats=[0.0, 1.5, 3.0],
	fine=False,
	null_reset=True,
	length=4.0,
	probabilities=1.0,
)
rpn_ramp_numeric = subsequence.Motif.rpn_ramp(
	parameter=0,
	start=0,
	end=16383,
	beat_start=0.0,
	beat_end=4.0,
	shape="linear",
	fine=True,
	null_reset=False,
	length=4.0,
	probability=1.0,
)

# 3. OSC: float discrete sends vs float ramp.
osc_discrete = subsequence.Motif.osc(
	address="/synth/cutoff",
	values=[0.2, 0.5, 0.8, 0.4],
	beats=[0.0, 1.0, 2.0, 3.0],
	length=4.0,
	probabilities=1.0,
)
osc_ramp = subsequence.Motif.osc_ramp(
	address="/synth/cutoff",
	start=0.1,
	end=1.0,
	beat_start=0.0,
	beat_end=4.0,
	shape="logarithmic",
	length=4.0,
	probability=1.0,
)

for motif in (nrpn_discrete, nrpn_ramp, rpn_named, rpn_ramp_numeric, osc_discrete, osc_ramp):
	assert len(motif.events) == 0


@composition.pattern(channel=CH_NRPN, beats=4)
def nrpn_pattern (p: subsequence.PatternBuilder) -> None:

	"""Alternate discrete 7-bit NRPN and 14-bit NRPN ramp."""

	combined = note_motif & (nrpn_discrete if p.cycle % 2 == 0 else nrpn_ramp)
	p.motif(combined, resolution=16)


@composition.pattern(channel=CH_RPN, beats=4)
def rpn_pattern (p: subsequence.PatternBuilder) -> None:

	"""Alternate named discrete RPN and numeric 14-bit RPN ramp."""

	combined = note_motif & (rpn_named if p.cycle % 2 == 0 else rpn_ramp_numeric)
	p.motif(combined, resolution=16)


@composition.pattern(channel=CH_OSC, beats=4)
def osc_pattern (p: subsequence.PatternBuilder) -> None:

	"""Alternate discrete OSC sends and logarithmic OSC ramp."""

	combined = note_motif & (osc_discrete if p.cycle % 2 == 0 else osc_ramp)
	p.motif(combined, resolution=16)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
