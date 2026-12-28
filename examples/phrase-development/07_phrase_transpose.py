"""Didactic example 07 - Phrase segment-preserving transformations.

Focuses on the seven ``Phrase`` transformation methods mirroring ``Motif``:

- ``transpose(steps=2)``: Shifts every segment diatonically by 2 scale steps.
- ``invert(pivot=Degree(3))``: Mirrors pitches around ``Degree(3)``.
- ``reverse()``: Reverses segment order and reverses each segment internally.
- ``rotate(1.5)``: Rotates the whole timeline wrapped modulo total length,
  then re-segments at the original boundaries.
- ``stretch(0.5)``: Halves time and segment lengths.
- ``quantize(0.5)``: Snaps note onsets segment-wise to a 0.5-beat grid.
- ``slice(2.0, 6.0)``: Cuts the whole timeline first, then re-segments at
  whichever original internal boundaries fall inside the window.

Uses a 2-segment phrase containing a note ringing across the internal
segment boundary at beat ``4.0`` so boundary-crossing behaviour is verified.

Renders 16 bars to ``07_phrase_transpose.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
COUNTER_CHANNEL = 2

# 2-segment phrase (4 + 4 = 8 beats) with a note at beat 3.0 lasting 2.5 beats
# (ringing across the internal boundary at beat 4.0).
seg_1 = subsequence.motif(
	[1, 3, 5],
	beats=[0.1, 1.4, 3.0],
	durations=[0.8, 0.8, 2.5],
	length=4.0,
)
seg_2 = subsequence.motif(
	[6, 5, 3],
	beats=[0.5, 2.0, 3.0],
	durations=[0.8, 0.8, 0.8],
	length=4.0,
)
base = subsequence.Phrase([seg_1, seg_2])
assert base.length == 8.0

t_transposed = base.transpose(steps=2)
t_inverted = base.invert(pivot=subsequence.Degree(3))
t_reversed = base.reverse()
t_rotated = base.rotate(1.5)
t_stretched = base.stretch(0.5)
t_quantized = base.quantize(0.5)
t_sliced = base.slice(2.0, 6.0)

assert len(t_transposed.segments) == 2 and t_transposed.length == 8.0
assert len(t_inverted.segments) == 2 and t_inverted.length == 8.0
assert len(t_reversed.segments) == 2 and t_reversed.length == 8.0
assert len(t_rotated.segments) == 2 and t_rotated.length == 8.0
assert len(t_stretched.segments) == 2 and t_stretched.length == 4.0
assert len(t_quantized.segments) == 2 and t_quantized.length == 8.0

# slice(2.0, 6.0) splits at the original internal boundary (beat 4.0 -> 2.0 in window).
assert len(t_sliced.segments) == 2
assert t_sliced.length == 4.0
assert t_sliced.segments[0].length == 2.0
assert t_sliced.segments[1].length == 2.0

# The note ringing across beat 4.0 belongs whole to segment 0 (its onset is at 3.0 -> 1.0).
crossing_notes = [e for e in t_sliced.segments[0].events if abs(e.beat - 1.0) < 1e-9]
assert len(crossing_notes) == 1

composition = subsequence.Composition(bpm=112, key="C", scale="major", seed=42)
composition.harmony(style="functional_major", cycle_beats=4, key_pull=0.25)

variants = [base, t_transposed, t_inverted, t_reversed, t_rotated, t_quantized]


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def transform_part (p: subsequence.PatternBuilder) -> None:

	"""Cycle through the phrase transformations every 2 bars."""

	idx = (p.cycle // 2) % len(variants)
	p.phrase(variants[idx], root=60, fit=0.0)


@composition.pattern(channel=COUNTER_CHANNEL, beats=4)
def stretch_slice_part (p: subsequence.PatternBuilder) -> None:

	"""Alternate the stretched (4-beat) and sliced (4-beat) phrases."""

	if (p.cycle // 2) % 2 == 0:
		p.phrase(t_stretched, root=72, fit=0.0)
	else:
		p.phrase(t_sliced, root=72, fit=0.0)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
