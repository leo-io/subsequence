"""Didactic example 02 - su.csim contour similarity.

Focuses on ``subsequence.sequence_utils.csim()`` (Marvin/Laprade CSIM), which
computes the fraction of unordered pairs ``(i, j)`` with ``i < j`` for which
two equal-length lines share the same order relation in ``{<, >, =}``:

- ``a``: ``Sequence[float]`` - first contour or pitch line.
- ``b``: ``Sequence[float]`` - second contour or pitch line of equal length.
- Returns ``float`` in ``[0.0, 1.0]`` (``1.0`` for identical shapes regardless
  of exact pitch height; raises ``ValueError`` when ``len(a) != len(b)``).

Key music-theory distinction demonstrated against reference ``[60, 67, 64]``
(CSEG ``[0, 2, 1]``):

1. Self-similarity (``[60, 67, 64]``): ``1.0``.
2. Transposed identical shape (``[65, 72, 69]``): ``1.0``.
3. One swapped pair (``[60, 64, 67]``): ``2/3``.
4. Inverted contour (``[2, 0, 1]``): ``0.0`` - all pairwise relations flip.
5. Retrograde (``[64, 67, 60]``): ``2/3`` - NOT ``0.0`` because both
   ``(0, 1)`` (ascending) and ``(1, 2)`` (descending) preserve their order
   relations. Marvin/Laprade CSIM on ``[0, 2, 1]`` vs ``[1, 2, 0]``
   yields ``2/3``.
6. Tied-pitch pair (``[0, 1, 1]`` vs ``[0, 1, 2]``): ``2/3``.

Renders 8 bars to ``02_su_csim.mid``.
"""

import math
import pathlib
from typing import List, Sequence, Tuple

import subsequence
from subsequence import sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
ONSETS: Tuple[float, ...] = (0.0, 1.0, 2.0)
DURATIONS: Tuple[float, ...] = (0.85, 0.85, 1.5)

REFERENCE: List[int] = [60, 67, 64]
TRANSPOSED: List[int] = [65, 72, 69]
ONE_SWAPPED: List[int] = [60, 64, 67]
INVERTED_RANK: List[int] = [2, 0, 1]
INVERTED_MIDI: List[int] = [72, 60, 66]
RETROGRADE: List[int] = [64, 67, 60]
TIED_A: List[int] = [0, 1, 1]
TIED_B: List[int] = [0, 1, 2]
TIED_A_MIDI: List[int] = [60, 67, 67]
TIED_B_MIDI: List[int] = [60, 64, 67]

score_self = su.csim(REFERENCE, REFERENCE)
score_transposed = su.csim(REFERENCE, TRANSPOSED)
score_swapped = su.csim(REFERENCE, ONE_SWAPPED)
score_inverted = su.csim(REFERENCE, INVERTED_RANK)
score_retrograde = su.csim(REFERENCE, RETROGRADE)
score_tied = su.csim(TIED_A, TIED_B)

assert math.isclose(score_self, 1.0)
assert math.isclose(score_transposed, 1.0)
assert math.isclose(score_swapped, 2 / 3)
assert math.isclose(score_inverted, 0.0)
assert math.isclose(score_retrograde, 2 / 3)
assert math.isclose(score_tied, 2 / 3)
assert math.isclose(su.csim([0, 2, 1], [1, 2, 0]), 2 / 3)
assert math.isclose(su.csim(REFERENCE, INVERTED_MIDI), 0.0)
assert math.isclose(su.csim(TIED_A_MIDI, TIED_B_MIDI), 2 / 3)

# Unequal-length inputs must raise ValueError.
raised_value_error = False
try:
	su.csim([60, 67], [60, 67, 64])
except ValueError:
	raised_value_error = True
assert raised_value_error, "csim() must raise ValueError for unequal-length inputs"

BAR_LINES: Tuple[Tuple[str, Sequence[int], float], ...] = (
	("reference", REFERENCE, score_self),
	("transposed", TRANSPOSED, score_transposed),
	("one_swapped", ONE_SWAPPED, score_swapped),
	("inverted", INVERTED_MIDI, score_inverted),
	("retrograde", RETROGRADE, score_retrograde),
	("tied_a", TIED_A_MIDI, score_tied),
	("tied_b", TIED_B_MIDI, score_tied),
	("reference_outro", REFERENCE, score_self),
)

composition = subsequence.Composition(bpm=108, key="C", scale="major", seed=42)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def similarity_lines (p: subsequence.PatternBuilder) -> None:

	"""Render each 3-note CSIM comparison case for 1 bar across 8 bars."""

	_label, pitches, _score = BAR_LINES[p.cycle % len(BAR_LINES)]

	for onset, duration, pitch in zip(ONSETS, DURATIONS, pitches):
		p.note(pitch, beat=onset, duration=duration, velocity=86)


if __name__ == "__main__":

	for label, pitches, score in BAR_LINES:
		print(f"{label:16s}: pitches={list(pitches)} cseg={su.cseg(pitches)} csim={score:.4f}")

	composition.render(bars=8, filename=OUTPUT_MIDI, split_channels=False)
