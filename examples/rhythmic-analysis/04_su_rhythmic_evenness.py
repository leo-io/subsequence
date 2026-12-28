"""Didactic example 04 - su.rhythmic_evenness geometric onset spread.

Focuses on ``subsequence.sequence_utils.rhythmic_evenness()`` and its
parameters:

- ``onsets``: 0-based onset indices (reduced modulo ``grid`` and de-duplicated).
- ``grid``: Total number of pulses placed evenly around a unit circle.
- ``normalize``: When ``True`` (default), divides the sum of pairwise chord
  lengths ``2 * sin(pi * d / grid)`` by the maximum possible sum for ``k``
  onsets, returning a value in ``(0, 1]``. When ``False``, returns the raw
  chord-length sum.

On ``grid=16``:
- Maximally even ``[0, 4, 8, 12]`` gives ``normalize=True -> 1.0`` and
  ``normalize=False -> ~9.6569``.
- Clustered ``[0, 1, 2, 3]`` gives ``normalize=True -> ~0.3948`` and
  ``normalize=False -> ~3.8124``.

Renders both patterns side by side over 8 bars to
``04_su_rhythmic_evenness.mid`` (``split_channels=False``).
"""

import math
import pathlib

import subsequence
from subsequence import sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

EVEN_CHANNEL = 1
CLUSTERED_CHANNEL = 2

GRID = 16
even_pattern = [0, 4, 8, 12]
clustered_pattern = [0, 1, 2, 3]

even_norm = su.rhythmic_evenness(even_pattern, GRID, normalize=True)
even_raw = su.rhythmic_evenness(even_pattern, GRID, normalize=False)
clustered_norm = su.rhythmic_evenness(clustered_pattern, GRID, normalize=True)
clustered_raw = su.rhythmic_evenness(clustered_pattern, GRID, normalize=False)

assert math.isclose(even_norm, 1.0, abs_tol=1e-9)
assert math.isclose(even_raw, 9.6569, abs_tol=1e-3)
assert math.isclose(clustered_norm, 0.3948, abs_tol=1e-3)
assert math.isclose(clustered_raw, 3.8124, abs_tol=1e-3)
assert even_norm > clustered_norm

print(f"even      {even_pattern} -> norm={even_norm:.4f}, raw={even_raw:.4f}")
print(f"clustered {clustered_pattern}   -> norm={clustered_norm:.4f}, raw={clustered_raw:.4f}")

composition = subsequence.Composition(bpm=112, key="C", scale="major", seed=42)


@composition.pattern(channel=EVEN_CHANNEL, beats=4)
def even_part (p: subsequence.PatternBuilder) -> None:

	"""Play maximally even [0, 4, 8, 12] on bars 1-4 and 7-8."""

	if p.cycle < 4 or p.cycle >= 6:
		for step in even_pattern:
			p.note(pitch=60, beat=step * 0.25, velocity=94, duration=0.2)


@composition.pattern(channel=CLUSTERED_CHANNEL, beats=4)
def clustered_part (p: subsequence.PatternBuilder) -> None:

	"""Play clustered [0, 1, 2, 3] on bars 3-6 for side-by-side comparison."""

	if 2 <= p.cycle < 6:
		for step in clustered_pattern:
			p.note(pitch=67, beat=step * 0.25, velocity=96, duration=0.18)


if __name__ == "__main__":

	composition.render(bars=8, filename=OUTPUT_MIDI, split_channels=False)
