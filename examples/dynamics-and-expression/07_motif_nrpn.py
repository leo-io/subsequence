"""Didactic example 07 - Motif.nrpn, nrpn_ramp, rpn, rpn_ramp, osc and osc_ramp.

Demonstrates three discrete/ramp control-motif pairs (NRPN, RPN, and OSC)
combined with note motifs via ``&`` over C-major harmony and bass.

Renders 16 bars to ``07_motif_nrpn.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CH_NRPN = 1
CH_RPN = 2
CH_OSC = 3
BASS_CHANNEL = 4

composition = subsequence.Composition(bpm=110, key="C", scale="major", seed=42)
composition.harmony(style="functional_major", cycle_beats=4)

NOTE_MOTIF = subsequence.Motif.generate(
	rhythm=[0.0, 1.0, 2.0, 3.0],
	length=4.0,
	scale="major",
	contour="ascending",
	durations=0.6,
	velocities=(72, 88),
	seed=42,
)
NRPN_DISC = subsequence.Motif.nrpn(parameter=1, values=[32, 64, 96, 120], beats=[0.0, 1.0, 2.0, 3.0], fine=False, null_reset=True, length=4.0)
NRPN_RAMP = subsequence.Motif.nrpn_ramp(parameter=1, start=0, end=16383, beat_start=0.0, beat_end=4.0, shape="ease_in_out", fine=True, null_reset=False, length=4.0)
RPN_DISC = subsequence.Motif.rpn(parameter="pitch_bend_sensitivity", values=[2, 7, 12], beats=[0.0, 1.5, 3.0], fine=False, null_reset=True, length=4.0)
RPN_RAMP = subsequence.Motif.rpn_ramp(parameter=0, start=0, end=16383, beat_start=0.0, beat_end=4.0, shape="linear", fine=True, null_reset=False, length=4.0)
OSC_DISC = subsequence.Motif.osc(address="/synth/cutoff", values=[0.2, 0.5, 0.8, 0.4], beats=[0.0, 1.0, 2.0, 3.0], length=4.0)
OSC_RAMP = subsequence.Motif.osc_ramp(address="/synth/cutoff", start=0.1, end=1.0, beat_start=0.0, beat_end=4.0, shape="logarithmic", length=4.0)


@composition.pattern(channel=CH_NRPN, beats=4)
def nrpn_pattern (p):

	"""Alternate discrete 7-bit NRPN and 14-bit NRPN ramp."""

	p.motif(NOTE_MOTIF & (NRPN_DISC if p.cycle % 2 == 0 else NRPN_RAMP), root=60, resolution=16)


@composition.pattern(channel=CH_RPN, beats=4)
def rpn_pattern (p):

	"""Alternate named discrete RPN and numeric 14-bit RPN ramp."""

	p.motif(NOTE_MOTIF & (RPN_DISC if p.cycle % 2 == 0 else RPN_RAMP), root=60, resolution=16)


@composition.pattern(channel=CH_OSC, beats=4)
def osc_pattern (p):

	"""Alternate discrete OSC sends and logarithmic OSC ramp."""

	p.motif(NOTE_MOTIF & (OSC_DISC if p.cycle % 2 == 0 else OSC_RAMP), root=60, resolution=16)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p, chord):

	"""Anchor each bar with chord.bass_note()."""

	p.bresenham(chord.bass_note(48, octave_offset=-1), pulses=3, velocity=(80, 92), duration=0.45)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
