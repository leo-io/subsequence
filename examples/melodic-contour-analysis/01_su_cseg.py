"""Didactic example 01 - su.cseg ordinal contour segments.

Focuses on ``subsequence.sequence_utils.cseg()`` (Morris's CSEG), which maps
any sequence of numeric pitches to 0-based dense ordinal ranks representing
its melodic shape independent of exact pitch height or interval size:

- ``pitches``: ``Sequence[float]`` of MIDI note numbers, frequencies, or any
  ordered numeric values. Returns ``List[int]`` with ``0`` assigned to the
  lowest distinct pitch and equal pitches sharing the same rank with no
  skipped integers.

Four matched 5-note lines are analysed and rendered across 8 bars (2 bars per
line):

1. Original line: ``[60, 67, 64, 69, 62]`` -> ``[0, 3, 2, 4, 1]``.
2. Chromatic transposition (``+5`` semitones): ``[65, 72, 69, 74, 67]`` ->
   identical CSEG ``[0, 3, 2, 4, 1]``.
3. Register inversion around ``60``: ``[60, 53, 56, 51, 58]`` -> exact
   complement ``[max_rank - r]`` = ``[4, 1, 2, 0, 3]``.
4. Tied-pitch variant: ``[60, 67, 64, 64, 69]`` -> dense ranking with a
   shared rank and no gap: ``[0, 2, 1, 1, 3]``.

A floating-point pitch sequence is also checked to confirm generality beyond
integer MIDI note numbers.

Renders 8 bars to ``01_su_cseg.mid``.
"""

import pathlib
from typing import List, Sequence, Tuple

import subsequence
from subsequence import sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
ONSETS: Tuple[float, ...] = (0.0, 0.75, 1.5, 2.25, 3.0)
DURATIONS: Tuple[float, ...] = (0.65, 0.65, 0.65, 0.65, 0.85)

ORIGINAL: List[int] = [60, 67, 64, 69, 62]
TRANSPOSED: List[int] = [p + 5 for p in ORIGINAL]
INVERTED: List[int] = [120 - p for p in ORIGINAL]
TIED: List[int] = [60, 67, 64, 64, 69]
FLOAT_LINE: List[float] = [60.0, 67.5, 64.25, 69.75, 62.5]

LINES: Tuple[Tuple[str, Sequence[int]], ...] = (
	("original", ORIGINAL),
	("transposed_+5", TRANSPOSED),
	("inverted_around_60", INVERTED),
	("tied_pitch", TIED),
)

cseg_original = su.cseg(ORIGINAL)
cseg_transposed = su.cseg(TRANSPOSED)
cseg_inverted = su.cseg(INVERTED)
cseg_tied = su.cseg(TIED)
cseg_float = su.cseg(FLOAT_LINE)

# Morris's CSEG invariants.
assert su.cseg([]) == []
assert cseg_original == [0, 3, 2, 4, 1], f"Unexpected original CSEG: {cseg_original}"
assert cseg_transposed == cseg_original, "Transposition must preserve exact CSEG"

max_rank = max(cseg_original)
assert cseg_inverted == [max_rank - r for r in cseg_original], (
	"Inversion must complement every rank as max_rank - r"
)
assert cseg_inverted == [4, 1, 2, 0, 3]

assert cseg_tied == [0, 2, 1, 1, 3], f"Expected dense tied ranking, got {cseg_tied}"
assert su.cseg([60, 67, 64, 64]) == [0, 2, 1, 1]
assert cseg_float == cseg_original, "Float sequence should produce identical CSEG"

composition = subsequence.Composition(bpm=108, key="C", scale="major", seed=42)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def contour_lines (p: subsequence.PatternBuilder) -> None:

	"""Render each 5-note contour variant for 2 bars across an 8-bar form."""

	section = (p.cycle // 2) % len(LINES)
	_label, pitches = LINES[section]

	for onset, duration, pitch in zip(ONSETS, DURATIONS, pitches):
		p.note(pitch, beat=onset, duration=duration, velocity=86)


if __name__ == "__main__":

	for label, pitches in LINES:
		print(f"{label:20s}: pitches={list(pitches)} -> cseg={su.cseg(pitches)}")
	print(f"{'float_line':20s}: pitches={FLOAT_LINE} -> cseg={cseg_float}")

	composition.render(bars=8, filename=OUTPUT_MIDI, split_channels=False)
