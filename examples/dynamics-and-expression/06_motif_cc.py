"""Didactic example 06 - Motif.cc, cc_ramp, pitch_bend and pitch_bend_ramp.

Demonstrates pure immutable control motifs combined with a harmonic note motif
via ``&`` and rendered with ``p.motif(..., resolution=16)`` over C-minor
harmony and bass.

Renders 16 bars to ``06_motif_cc.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CH_CC = 1
CH_PITCH_BEND = 2
BASS_CHANNEL = 3

composition = subsequence.Composition(bpm=108, key="C", scale="minor", seed=42)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)

NOTE_MOTIF = subsequence.Motif.notes(notes=[60, 63, 67, 70], beats=[0.0, 1.0, 2.0, 3.0], durations=0.75, velocities=(74, 92), length=4.0)
CC_DISCRETE = subsequence.Motif.cc(control=74, values=[30, 70, 110, 50], beats=[0.0, 1.0, 2.0, 3.0], length=4.0)
CC_LINEAR = subsequence.Motif.cc_ramp(control=74, start=20, end=120, beat_start=0.0, beat_end=4.0, shape="linear", length=4.0)
CC_EASED = subsequence.Motif.cc_ramp(control=74, start=20, end=120, beat_start=0.5, beat_end=3.5, shape="ease_in_out", length=4.0, probability=0.7)
PB_DISCRETE = subsequence.Motif.pitch_bend(values=[-0.5, 0.0, 0.5], beats=[0.0, 1.5, 3.0], length=4.0)
PB_RAMP = subsequence.Motif.pitch_bend_ramp(start=-1.0, end=1.0, beat_start=0.0, beat_end=4.0, shape="s_curve", length=4.0)


@composition.pattern(channel=CH_CC, beats=4)
def cc_expression (p: subsequence.PatternBuilder) -> None:

	"""Alternate discrete CC, linear ramp, and eased probabilistic ramp."""

	ctrl = (CC_DISCRETE, CC_LINEAR, CC_EASED)[p.cycle % 3]
	p.motif(NOTE_MOTIF & ctrl, resolution=16)


@composition.pattern(channel=CH_PITCH_BEND, beats=4)
def pb_expression (p: subsequence.PatternBuilder) -> None:

	"""Alternate discrete pitch bend and s_curve pitch-bend ramp."""

	ctrl = PB_DISCRETE if p.cycle % 2 == 0 else PB_RAMP
	p.motif(NOTE_MOTIF & ctrl, resolution=16)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
