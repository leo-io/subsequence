"""Didactic example 04 - Motif.stretch and Motif.quantize.

Focuses on rhythmic augmentation/diminution and grid quantization:

- ``stretch(factor: float)``: Scales note beats, durations, control spans, and
  ``length`` by ``factor`` (``2.0`` = half-time augmentation, ``0.5`` =
  double-time diminution).
- ``quantize(grid: float)``: Snaps note onsets to the nearest multiple of
  ``grid`` beats using **round-half-up** (exact midpoints such as ``0.25`` on a
  ``0.5`` grid snap LATER to ``0.5``, not Python banker's rounding). An onset
  that snaps to ``length`` wraps to ``0.0``. Control gestures are untouched.

Renders 16 bars to ``04_motif_stretch.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

MOTIF_CHANNEL = 1

composition = subsequence.Composition(bpm=120, key="A", scale="minor", seed=42)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.25)

off_grid_notes = subsequence.Motif.degrees(
	[1, 3, 5, 4, 2],
	beats=[0.25, 1.12, 2.38, 3.15, 3.8],
	velocities=[94, 80, 88, 76, 86],
	durations=[0.4, 0.35, 0.45, 0.3, 0.25],
	length=4.0,
)
control_sweep = subsequence.Motif.cc_ramp(
	control=74,
	start=32,
	end=112,
	beat_start=0.0,
	beat_end=4.0,
	length=4.0,
)
source = off_grid_notes & control_sweep
original_events = source.events

stretched_aug = source.stretch(2.0)
stretched_dim = source.stretch(0.5)
quantized_16th = source.quantize(0.25)
quantized_8th = source.quantize(0.5)

# Source immutability.
assert source.events == original_events

# stretch scales beats, durations, control spans, and length.
assert stretched_aug.length == 8.0
assert stretched_aug.controls[0].span == 8.0
assert stretched_aug.events[0].beat == 0.5
assert stretched_aug.events[0].duration == 0.8

assert stretched_dim.length == 2.0
assert stretched_dim.controls[0].span == 2.0
assert stretched_dim.events[0].beat == 0.125
assert stretched_dim.events[0].duration == 0.2

# quantize uses round-half-up (0.25 -> 0.5 on grid=0.5) and wraps 3.8 -> 4.0 -> 0.0.
assert 0.5 in quantized_8th.onsets()
assert 0.0 in quantized_8th.onsets()
assert quantized_8th.controls == source.controls
assert quantized_16th.controls == source.controls


@composition.pattern(channel=MOTIF_CHANNEL, beats=4)
def rhythmic_line (p: subsequence.PatternBuilder) -> None:

	"""Cycle source, stretched (diminished / augmented halves), and quantized versions."""

	phase = p.cycle % 4

	if phase == 0:
		p.motif(source, root=57, fit=0.0)
	elif phase == 1:
		p.phrase(stretched_dim + stretched_dim, root=57, fit=0.0)
	elif phase == 2:
		p.motif(stretched_aug.slice(0.0, 4.0), root=57, fit=0.0)
	else:
		p.motif(quantized_8th if p.cycle < 12 else quantized_16th, root=57, fit=0.0)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
