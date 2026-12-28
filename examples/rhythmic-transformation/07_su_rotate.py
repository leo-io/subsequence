"""Didactic example 07 - su.rotate and su.displace circular shifts.

Focuses exclusively on ``subsequence.sequence_utils.rotate()`` and
``subsequence.sequence_utils.displace()``:

- ``rotate(indices, shift, length)``: Shifts sparse integer step indices
  modulo ``length`` (positive = later/right, negative = earlier/left).
- ``displace(sequence, amount)``: Phase-shifts any dense per-step list by
  ``amount`` modulo ``len(sequence)`` (positive = right/later, negative =
  left/earlier).

Expresses one asymmetric rhythm (``[0, 3, 14, 15]`` on ``length=16``) both as
sparse indices and as an equivalent dense binary sequence, applies
``shift=+1``, ``-1``, and ``16``, and asserts
``sequence_to_indices(displace(seq, s)) == sorted(rotate(idx, s, 16))``.

Renders 16 bars to ``07_su_rotate.mid``.
"""

import pathlib

import subsequence
from subsequence import sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

DRUM_CHANNEL = 10
DRUM_MAP = {"kick": 36, "rimshot": 37}
LENGTH = 16
INDICES = [0, 3, 14, 15]
SEQUENCE = [1 if i in INDICES else 0 for i in range(LENGTH)]

composition = subsequence.Composition(bpm=118, key="C", scale="minor", seed=42)


def _verify_contracts () -> None:

	"""Assert sparse rotate and dense displace agree for +1, -1, and 16."""

	for shift in (1, -1, 16):
		rotated = su.rotate(INDICES, shift, LENGTH)
		displaced = su.displace(SEQUENCE, shift)
		assert su.sequence_to_indices(displaced) == sorted(rotated)

	assert su.rotate(INDICES, 16, LENGTH) == INDICES
	assert su.displace(SEQUENCE, 16) == SEQUENCE
	assert su.displace([], 3) == []


_verify_contracts()


@composition.pattern(channel=DRUM_CHANNEL, beats=4, drum_note_map=DRUM_MAP)
def rotate_displace_showcase (p: subsequence.PatternBuilder) -> None:

	"""Alternate source, +1, -1, and +16 shifts across 4-bar phrases."""

	shifts = (0, 1, -1, 16)
	shift = shifts[p.cycle % len(shifts)]

	p.hit_steps("kick", [0, 4, 8, 12], velocity=82, duration=0.25, grid=LENGTH)
	sparse_hits = sorted(su.rotate(INDICES, shift, LENGTH))
	dense_hits = su.sequence_to_indices(su.displace(SEQUENCE, shift))
	assert sparse_hits == dense_hits

	p.hit_steps("rimshot", sparse_hits, velocity=100, duration=0.125, grid=LENGTH)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
