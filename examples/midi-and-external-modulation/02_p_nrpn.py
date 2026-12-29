"""Didactic example 02 - p.nrpn and p.nrpn_ramp 14-bit parameter automation.

Demonstrates ``PatternBuilder.nrpn()`` (default ``fine=False``) and
``PatternBuilder.nrpn_ramp()`` (default ``fine=True``) with ``nrpn_name_map``
aliases and ``null_reset`` toggling over D-minor harmony and bass.

Renders 16 bars to ``02_p_nrpn.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

SYNTH_CHANNEL = 1
BASS_CHANNEL = 2
NRPN_MAP = {"filter_cutoff": 99}

composition = subsequence.Composition(bpm=120, key="D", scale="minor", seed=42)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)


@composition.pattern(channel=SYNTH_CHANNEL, beats=4, nrpn_name_map=NRPN_MAP, voice_leading=True)
def nrpn_automation (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Alternate discrete NRPN writes with linear and ease_in_out ramps."""

	p.strum(chord, root=62, count=4, spacing=0.04, direction="low_to_high", velocity=(66, 82), legato=0.9)

	phase = p.cycle % 4
	if phase == 0:
		p.nrpn("filter_cutoff", 64, beat=0.0)
		p.nrpn(99, 12000, beat=2.0, fine=True)
	elif phase == 1:
		p.nrpn_ramp("filter_cutoff", 1000, 12000, beat_start=0.0, beat_end=3.0, resolution=4, shape="linear", null_reset=True)
	elif phase == 2:
		p.nrpn_ramp(99, 12000, 2000, beat_start=0.0, beat_end=3.0, resolution=4, shape="linear", null_reset=False)
	else:
		p.nrpn_ramp("filter_cutoff", 2000, 14000, beat_start=0.0, beat_end=3.5, resolution=8, shape="ease_in_out", null_reset=True)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
