"""Didactic example 02 - p.nrpn and p.nrpn_ramp 14-bit parameter automation.

Focuses on ``PatternBuilder.nrpn()`` and ``PatternBuilder.nrpn_ramp()`` and
their parameters and default precision asymmetry:

- ``parameter``: 14-bit NRPN parameter number (``0..16383``) or a string name
  resolved via the pattern's ``nrpn_name_map`` (e.g. ``"filter_cutoff" -> 99``).
- ``value``: Parameter value - ``0..127`` when ``fine=False``, ``0..16383``
  when ``fine=True``.
- ``fine``: **Default precision differs** - ``nrpn()`` defaults to
  ``fine=False`` (Data Entry MSB only, CC 6), whereas ``nrpn_ramp()`` defaults
  to ``fine=True`` (Data Entry MSB + LSB, CC 6 + CC 38, two CCs per step).
- ``null_reset``: When ``True`` (default), appends the RPN NULL sentinel
  (CC 101=127, CC 100=127) to deselect the active parameter once at the end.
- ``beat_start`` / ``beat_end``: Ramp span in beats (``beat_end=None`` defaults
  to pattern length).
- ``resolution``: Control steps between emitted NRPN updates (``nrpn_ramp()``
  defaults to ``4``). Larger ``resolution`` reduces message density.
- ``shape``: Easing curve name (``"linear"`` vs ``"ease_in_out"``).

Renders 16 bars to ``02_p_nrpn.mid``.
"""

import pathlib

import mido
import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

SYNTH_CHANNEL = 1
NRPN_MAP = {"filter_cutoff": 99}

composition = subsequence.Composition(bpm=120, key="D", scale="minor", seed=42)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)

# Verify discrete fine=False vs fine=True defaults and ramp null_reset / resolution / shape.
p_coarse = subsequence.pattern.Pattern(channel=1, length=4)
subsequence.PatternBuilder(p_coarse, cycle=0, nrpn_name_map=NRPN_MAP).nrpn("filter_cutoff", 90, beat=0.0)
p_fine = subsequence.pattern.Pattern(channel=1, length=4)
subsequence.PatternBuilder(p_fine, cycle=0, nrpn_name_map=NRPN_MAP).nrpn(99, 8192, beat=0.0, fine=True)

# nrpn(fine=False, null_reset=True): CC99, CC98, CC6, CC101, CC100 (5 events).
# nrpn(fine=True, null_reset=True): CC99, CC98, CC6, CC38, CC101, CC100 (6 events).
assert len(p_coarse.cc_events) == 5
assert len(p_fine.cc_events) == 6
assert [ev.control for ev in p_coarse.cc_events] == [99, 98, 6, 101, 100]
assert [ev.control for ev in p_fine.cc_events] == [99, 98, 6, 38, 101, 100]

ramp_reset = subsequence.pattern.Pattern(channel=1, length=4)
subsequence.PatternBuilder(ramp_reset, cycle=0).nrpn_ramp(
	99, 1000, 12000, beat_start=0.0, beat_end=3.0, resolution=4, shape="linear", null_reset=True,
)
ramp_no_reset = subsequence.pattern.Pattern(channel=1, length=4)
subsequence.PatternBuilder(ramp_no_reset, cycle=0).nrpn_ramp(
	99, 1000, 12000, beat_start=0.0, beat_end=3.0, resolution=4, shape="linear", null_reset=False,
)
ramp_sparse = subsequence.pattern.Pattern(channel=1, length=4)
subsequence.PatternBuilder(ramp_sparse, cycle=0).nrpn_ramp(
	99, 1000, 12000, beat_start=0.0, beat_end=3.0, resolution=8, shape="ease_in_out", null_reset=True,
)

assert [(ev.control, ev.value) for ev in ramp_reset.cc_events[-2:]] == [(101, 127), (100, 127)]
assert len(ramp_reset.cc_events) == len(ramp_no_reset.cc_events) + 2
assert len(ramp_reset.cc_events) > len(ramp_sparse.cc_events)


@composition.pattern(channel=SYNTH_CHANNEL, beats=4, nrpn_name_map=NRPN_MAP)
def nrpn_automation (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Alternate discrete 7-bit/14-bit NRPN writes with linear and ease_in_out ramps."""

	phase = p.cycle % 4
	p.chord(chord.tones(root=62, count=3), beat=0.0, duration=3.5, velocity=76)

	if phase == 0:
		# Discrete 7-bit (default fine=False) and 14-bit (fine=True) writes.
		p.nrpn("filter_cutoff", 64, beat=0.0)
		p.nrpn(99, 12000, beat=2.0, fine=True)

	elif phase == 1:
		# Default fine=True, resolution=4, null_reset=True, linear ramp.
		p.nrpn_ramp("filter_cutoff", 1000, 12000, beat_start=0.0, beat_end=3.0, resolution=4, shape="linear", null_reset=True)

	elif phase == 2:
		# Same ramp without null_reset for chaining consecutive writes.
		p.nrpn_ramp(99, 12000, 2000, beat_start=0.0, beat_end=3.0, resolution=4, shape="linear", null_reset=False)

	else:
		# Coarser resolution=8 with ease_in_out easing curve.
		p.nrpn_ramp("filter_cutoff", 2000, 14000, beat_start=0.0, beat_end=3.5, resolution=8, shape="ease_in_out", null_reset=True)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
	midi_file = mido.MidiFile(OUTPUT_MIDI)
	nrpn_selects = [
		msg for track in midi_file.tracks for msg in track
		if msg.type == "control_change" and msg.control in (99, 98)
	]
	assert len(nrpn_selects) > 0
