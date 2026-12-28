"""Didactic example 03 - p.rpn and p.rpn_ramp registered MIDI parameter automation.

Focuses on ``PatternBuilder.rpn()`` and ``PatternBuilder.rpn_ramp()`` and their
parameters:

- ``parameter``: 14-bit RPN number (``0..16383``) or a standard named RPN
  literal (e.g. ``"pitch_bend_sensitivity"``, ``"channel_fine_tuning"``,
  ``"channel_coarse_tuning"``, ``"modulation_depth_range"``,
  ``"tuning_program_select"``, ``"tuning_bank_select"``).
- ``value``: Parameter value - ``0..127`` when ``fine=False``, ``0..16383``
  when ``fine=True``. For ``"pitch_bend_sensitivity"``, encode as
  ``semitones * 128 + cents`` with ``fine=True``.
- ``fine``: Same default asymmetry as NRPN - ``rpn()`` defaults to
  ``fine=False`` (MSB only), ``rpn_ramp()`` defaults to ``fine=True`` (MSB+LSB).
- ``null_reset``: When ``True`` (default), appends the RPN NULL sentinel
  (CC 101=127, CC 100=127) once at the end.
- ``beat_start`` / ``beat_end``: Ramp span in beats.
- ``resolution``: Control steps between updates (default ``4``).
- ``shape``: Easing curve name (default ``"linear"``).

Renders 16 bars to ``03_p_rpn.mid``.
"""

import pathlib

import mido
import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

SYNTH_CHANNEL = 1

composition = subsequence.Composition(bpm=118, key="A", scale="minor", seed=42)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)

# Verify named RPN pitch_bend_sensitivity (fine=True), channel_coarse_tuning (fine=False),
# and channel_fine_tuning ramp with null_reset=True vs null_reset=False.
p_pbs = subsequence.pattern.Pattern(channel=1, length=4)
subsequence.PatternBuilder(p_pbs, cycle=0).rpn("pitch_bend_sensitivity", 4 * 128 + 50, beat=0.0, fine=True)
assert [ev.control for ev in p_pbs.cc_events] == [101, 100, 6, 38, 101, 100]
assert p_pbs.cc_events[2].value == 4
assert p_pbs.cc_events[3].value == 50

p_coarse = subsequence.pattern.Pattern(channel=1, length=4)
subsequence.PatternBuilder(p_coarse, cycle=0).rpn("channel_coarse_tuning", 64, beat=0.0, fine=False)
assert [ev.control for ev in p_coarse.cc_events] == [101, 100, 6, 101, 100]

ramp_reset = subsequence.pattern.Pattern(channel=1, length=4)
subsequence.PatternBuilder(ramp_reset, cycle=0).rpn_ramp(
	"channel_fine_tuning", 4096, 12288, beat_start=0.0, beat_end=3.0, resolution=4, shape="linear", null_reset=True,
)
ramp_no_reset = subsequence.pattern.Pattern(channel=1, length=4)
subsequence.PatternBuilder(ramp_no_reset, cycle=0).rpn_ramp(
	"channel_fine_tuning", 4096, 12288, beat_start=0.0, beat_end=3.0, resolution=4, shape="linear", null_reset=False,
)
assert [(ev.control, ev.value) for ev in ramp_reset.cc_events[-2:]] == [(101, 127), (100, 127)]
assert len(ramp_reset.cc_events) == len(ramp_no_reset.cc_events) + 2


@composition.pattern(channel=SYNTH_CHANNEL, beats=4)
def rpn_automation (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Configure pitch bend sensitivity, coarse tuning, and fine-tuning ramps."""

	phase = p.cycle % 4
	p.chord(chord.tones(root=57, count=3), beat=0.0, duration=3.5, velocity=78)

	if phase == 0:
		# 4 semitones + 50 cents with fine=True.
		p.rpn("pitch_bend_sensitivity", 4 * 128 + 50, beat=0.0, fine=True)

	elif phase == 1:
		# Discrete 7-bit coarse tuning write (default fine=False).
		p.rpn("channel_coarse_tuning", 64, beat=0.0)

	elif phase == 2:
		# Fine tuning ramp with null_reset=True (default).
		p.rpn_ramp("channel_fine_tuning", 4096, 12288, beat_start=0.0, beat_end=3.0, resolution=4, shape="linear", null_reset=True)

	else:
		# Fine tuning ramp with null_reset=False.
		p.rpn_ramp("channel_fine_tuning", 12288, 8192, beat_start=0.0, beat_end=3.0, resolution=4, shape="ease_in_out", null_reset=False)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
	midi_file = mido.MidiFile(OUTPUT_MIDI)
	rpn_selects = [
		msg for track in midi_file.tracks for msg in track
		if msg.type == "control_change" and msg.control in (101, 100)
	]
	assert len(rpn_selects) > 0
