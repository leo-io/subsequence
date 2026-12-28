"""Didactic example 01 - p.cc and p.cc_ramp discrete and continuous MIDI CC automation.

Focuses on ``PatternBuilder.cc()`` and ``PatternBuilder.cc_ramp()`` and their
parameters:

- ``control``: MIDI CC number (``0..127``) or a string name resolved via the
  pattern's ``cc_name_map`` (e.g. ``"cutoff" -> 74``).
- ``value``: Discrete 7-bit CC value (``0..127``) written by ``p.cc()``.
- ``beat``: Beat position within the pattern, including fractional beats
  (``0.0``, ``1.5``, ``3.25``).
- ``start`` / ``end``: Starting and ending 7-bit CC values for ``p.cc_ramp()``,
  both ascending (``20 -> 115``) and descending (``115 -> 20``).
- ``beat_start`` / ``beat_end``: Beat span for the ramp. When ``beat_end=None``,
  the ramp defaults to the pattern length.
- ``shape``: Easing curve name (``"linear"`` vs ``"exponential"``).
- ``resolution``: Control steps between emitted CC messages (``1`` = dense,
  ``8`` = coarse). Larger ``resolution`` reduces message density.

Renders 16 bars to ``01_p_cc.mid``.
"""

import pathlib

import mido
import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
CC_MAP = {"cutoff": 74}

composition = subsequence.Composition(bpm=120, key="C", scale="minor", seed=42)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)

# Verify discrete, ascending/descending, shape, resolution, and beat_end=None contracts.
probe_dense = subsequence.pattern.Pattern(channel=1, length=4)
probe_builder_dense = subsequence.PatternBuilder(probe_dense, cycle=0, cc_name_map=CC_MAP)
probe_builder_dense.cc("cutoff", 32, beat=0.0)
probe_builder_dense.cc(74, 80, beat=1.5)
probe_builder_dense.cc("cutoff", 110, beat=3.25)
assert len(probe_dense.cc_events) == 3
assert [ev.control for ev in probe_dense.cc_events] == [74, 74, 74]
assert [ev.value for ev in probe_dense.cc_events] == [32, 80, 110]

ramp_linear_dense = subsequence.pattern.Pattern(channel=1, length=4)
subsequence.PatternBuilder(ramp_linear_dense, cycle=0).cc_ramp(
	74, 20, 115, beat_start=0.5, beat_end=3.5, resolution=1, shape="linear",
)
ramp_linear_coarse = subsequence.pattern.Pattern(channel=1, length=4)
subsequence.PatternBuilder(ramp_linear_coarse, cycle=0).cc_ramp(
	74, 20, 115, beat_start=0.5, beat_end=3.5, resolution=8, shape="linear",
)
ramp_exp_dense = subsequence.pattern.Pattern(channel=1, length=4)
subsequence.PatternBuilder(ramp_exp_dense, cycle=0).cc_ramp(
	74, 20, 115, beat_start=0.5, beat_end=3.5, resolution=1, shape="exponential",
)
ramp_default_end = subsequence.pattern.Pattern(channel=1, length=4)
subsequence.PatternBuilder(ramp_default_end, cycle=0).cc_ramp(
	74, 115, 20, beat_start=0.5, beat_end=None, resolution=4, shape="linear",
)

assert len(ramp_linear_dense.cc_events) > len(ramp_linear_coarse.cc_events)
mid_idx = len(ramp_linear_dense.cc_events) // 2
assert ramp_exp_dense.cc_events[mid_idx].value < ramp_linear_dense.cc_events[mid_idx].value
assert ramp_default_end.cc_events[-1].pulse >= int(3.5 * ramp_default_end.pulses_per_beat)
assert ramp_default_end.cc_events[0].value > ramp_default_end.cc_events[-1].value


@composition.pattern(channel=LEAD_CHANNEL, beats=4, cc_name_map=CC_MAP)
def filter_sweep (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Pair a sustained chord pulse with discrete CC writes and varied CC ramps."""

	phase = p.cycle % 4
	p.chord(chord.tones(root=60, count=3), beat=0.0, duration=3.5, velocity=78)

	if phase == 0:
		# Discrete CC 74 writes on fractional beats using both name and int.
		p.cc("cutoff", 32, beat=0.0)
		p.cc(74, 80, beat=1.5)
		p.cc("cutoff", 110, beat=3.25)

	elif phase == 1:
		# Ascending linear ramp, dense resolution (resolution=1).
		p.cc_ramp("cutoff", 20, 115, beat_start=0.5, beat_end=3.5, resolution=1, shape="linear")

	elif phase == 2:
		# Ascending exponential ramp, coarse resolution (resolution=8).
		p.cc_ramp(74, 20, 115, beat_start=0.5, beat_end=3.5, resolution=8, shape="exponential")

	else:
		# Descending linear ramp with beat_end=None (defaults to pattern length).
		p.cc_ramp("cutoff", 115, 20, beat_start=0.5, beat_end=None, resolution=4, shape="linear")


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
	midi_file = mido.MidiFile(OUTPUT_MIDI)
	cc74_msgs = [
		msg for track in midi_file.tracks for msg in track
		if msg.type == "control_change" and msg.control == 74
	]
	assert len(cc74_msgs) > 0
