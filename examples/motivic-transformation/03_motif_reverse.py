"""Didactic example 03 - Motif.reverse and Motif.rotate.

Focuses on retrograde mirroring and cyclic temporal displacement:

- ``reverse()``: Mirrors note onsets around the downbeat within ``length`` and
  **reverses control ramp direction** (a rising sweep becomes a falling sweep).
  Applying it twice restores the original motif (``m.reverse().reverse() == m``).
- ``rotate(beats: float)``: Shifts every onset and control beat by ``beats``,
  wrapping modulo ``length`` so note onsets always satisfy ``0 <= e.beat < length``.
  Rotating by ``m.length`` returns the exact original motif.

Renders 16 bars to ``03_motif_reverse.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

MOTIF_CHANNEL = 1

composition = subsequence.Composition(bpm=118, key="G", scale="minor", seed=42)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.25)

asymmetric_notes = subsequence.Motif.degrees(
	[1, 2, 3, 5, 7],
	beats=[0.0, 0.5, 1.25, 2.5, 3.0],
	velocities=[98, 76, 88, 92, 82],
	durations=[0.3, 0.6, 1.0, 0.35, 0.75],
	length=4.0,
)
filter_ramp = subsequence.Motif.cc_ramp(
	control=74,
	start=24,
	end=116,
	beat_start=0.0,
	beat_end=4.0,
	shape="ease_in",
	length=4.0,
)
source = asymmetric_notes & filter_ramp
original_events = source.events
original_controls = source.controls

reversed_motif = source.reverse()
rotated_pos = source.rotate(1.0)
rotated_neg = source.rotate(-0.5)

# Source immutability.
assert source.events == original_events
assert source.controls == original_controls

# Retrograde involution and reversed ramp direction.
assert reversed_motif.reverse() == source
assert len(reversed_motif.controls) == 1
assert reversed_motif.controls[0].start == source.controls[0].end
assert reversed_motif.controls[0].end == source.controls[0].start

# Rotation identity and modulo wrapping.
assert source.rotate(source.length) == source
for transformed in (reversed_motif, rotated_pos, rotated_neg):
	for event in transformed.events:
		assert 0.0 <= event.beat < source.length

variants = [source, reversed_motif, rotated_pos, rotated_neg]


@composition.pattern(channel=MOTIF_CHANNEL, beats=4)
def motivic_line (p: subsequence.PatternBuilder) -> None:

	"""Cycle source, reverse(), rotate(1.0), and rotate(-0.5)."""

	p.motif(variants[p.cycle % 4], root=55, fit=0.0)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
