"""Didactic example 05 - su.sequence_to_indices binary-to-onset bridge.

Focuses on ``subsequence.sequence_utils.sequence_to_indices()``:

- ``sequence``: Binary step sequence (``0`` for rest, non-zero for hit).
  Returns a sorted 0-based ``List[int]`` of active step positions.

Demonstrates three 16-step grids:
1. Empty: ``[0] * 16`` -> ``[]``.
2. Full: ``[1] * 16`` -> ``[0, 1, ..., 15]``.
3. Sparse: a 16-step ``son_clave_3_2``-like binary list.

Feeds each resulting 0-based index list directly with its original ``grid=16``
into ``su.syncopation``, ``su.offbeatness``, and ``su.rhythmic_evenness``,
guarding the empty onset list cleanly before calling downstream analysis.

Renders 8 bars to ``05_su_sequence_to_indices.mid`` (``split_channels=False``).
"""

import pathlib
import typing

import subsequence
from subsequence import sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CLAVE_CHANNEL = 1
FULL_CHANNEL = 2

GRID = 16
empty_seq = [0] * GRID
full_seq = [1] * GRID
clave_seq = [1, 0, 0, 1, 0, 0, 1, 0, 0, 0, 1, 0, 1, 0, 0, 0]

cases: typing.List[typing.Tuple[str, typing.List[int]]] = [
	("empty", empty_seq),
	("full", full_seq),
	("clave", clave_seq),
]

for name, seq in cases:
	indices = su.sequence_to_indices(seq)

	# Verify length, 0-based ordering, and round-trip reconstruction.
	assert len(indices) == sum(1 for v in seq if v)
	assert indices == sorted(indices)
	assert [1 if i in indices else 0 for i in range(GRID)] == [1 if v else 0 for v in seq]

	if not indices:
		print(f"{name:5s} -> indices={indices} (guarded: no onsets for analysis)")
		continue

	sync_score = su.syncopation(indices, GRID)
	off_count = su.offbeatness(indices, GRID)
	even_score = su.rhythmic_evenness(indices, GRID, normalize=True)
	print(
		f"{name:5s} -> indices={indices} | "
		f"syncopation={sync_score:.4f}, offbeatness={off_count}, evenness={even_score:.4f}"
	)

clave_indices = su.sequence_to_indices(clave_seq)
full_indices = su.sequence_to_indices(full_seq)
assert su.sequence_to_indices(empty_seq) == []
assert full_indices == list(range(GRID))
assert clave_indices == [0, 3, 6, 10, 12]

composition = subsequence.Composition(bpm=118, key="C", scale="minor", seed=42)


@composition.pattern(channel=CLAVE_CHANNEL, beats=4)
def clave_part (p: subsequence.PatternBuilder) -> None:

	"""Render the sparse son-clave-like index list across all 8 bars."""

	for step in clave_indices:
		p.note(pitch=75, beat=step * 0.25, velocity=100, duration=0.18)


@composition.pattern(channel=FULL_CHANNEL, beats=4)
def full_grid_part (p: subsequence.PatternBuilder) -> None:

	"""Render the full 16-step grid quietly on bars 5-8 for contrast."""

	if p.cycle >= 4:
		for step in full_indices:
			p.note(pitch=42, beat=step * 0.25, velocity=48, duration=0.1)


if __name__ == "__main__":

	composition.render(bars=8, filename=OUTPUT_MIDI, split_channels=False)
