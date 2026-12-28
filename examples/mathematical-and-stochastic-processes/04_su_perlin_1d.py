"""Didactic example 04 - su.perlin_1d and su.perlin_1d_sequence.

Focuses exclusively on ``subsequence.sequence_utils.perlin_1d()`` and
``subsequence.sequence_utils.perlin_1d_sequence()``:

- ``perlin_1d(x, seed=0)``: Single smooth gradient-noise sample in
  ``[0.0, 1.0]``.
- ``perlin_1d_sequence(start, spacing, count, seed=0)``: Sample ``count``
  evenly spaced points starting at ``start`` with step ``spacing``.

Verifies exact element-wise equivalence between calling ``perlin_1d`` in a
comprehension and calling ``perlin_1d_sequence``. Compares fine
``spacing = 0.05`` (bars 1-8, smooth drift) against coarse ``spacing = 0.6``
(bars 9-16, jagged modulation), anchoring ``start = p.bar * p.grid * spacing``
for continuous cross-bar trajectories.

Renders 16 bars to ``04_su_perlin_1d.mid``.
"""

import pathlib

import subsequence
import subsequence.sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
SEED = 7
FINE_SPACING = 0.05
COARSE_SPACING = 0.6
COUNT = 16
PITCHES = [60, 62, 63, 65, 67, 70, 72]

# Verify exact element-wise equivalence between perlin_1d and perlin_1d_sequence.
check_start = 1.25
manual_seq = [su.perlin_1d(check_start + i * FINE_SPACING, seed=SEED) for i in range(COUNT)]
batch_seq = su.perlin_1d_sequence(start=check_start, spacing=FINE_SPACING, count=COUNT, seed=SEED)
assert manual_seq == batch_seq
assert all(0.0 <= v <= 1.0 for v in batch_seq)

composition = subsequence.Composition(bpm=116, key="C", scale="minor", seed=SEED)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def perlin_line (p: subsequence.PatternBuilder) -> None:

	"""Compare fine (0.05) and coarse (0.6) Perlin 1D spacing across 16 bars."""

	spacing = FINE_SPACING if p.cycle < 8 else COARSE_SPACING
	start = p.bar * p.grid * spacing
	curve = su.perlin_1d_sequence(start=start, spacing=spacing, count=p.grid, seed=SEED)

	for i, val in enumerate(curve):
		pitch = PITCHES[int(val * (len(PITCHES) - 1))]
		velocity = int(round(48 + val * 68))
		p.note(pitch=pitch, beat=i * 0.25, velocity=velocity, duration=0.2)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
