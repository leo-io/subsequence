"""Didactic example 02 - Tymoczko taxicab voice-leading distance with su.vl_distance.

Demonstrates ``su.vl_distance(source, target, pitch_classes=True)`` across
three contrasting chord pairs with both ``pitch_classes=True`` and
``pitch_classes=False``, plus empty-chord validation.

Parameters demonstrated:
- ``source``: First chord as a ``Sequence[int]`` of MIDI pitches or pitch classes.
- ``target``: Second chord as a ``Sequence[int]`` of MIDI pitches or pitch classes.
- ``pitch_classes``:
  - ``True`` (default): reduces pitches mod 12 and uses circular shortest-path
    distance (tritone = 6).
  - ``False``: compares literal MIDI semitone intervals between concrete voicings.

Pairs tested:
1. Reordered identical voicing: ``[60, 64, 67]`` vs ``[67, 60, 64]`` -> ``0`` vs ``0``.
2. Octave-displaced inversion: ``[60, 64, 67]`` vs ``[64, 67, 72]`` -> ``0`` vs ``12``.
3. Unequal cardinality triad vs seventh: ``[60, 64, 67]`` vs ``[60, 64, 67, 71]``
   (surjective assignment doubles a triad tone at zero extra cost for the triad tones).

Renders 16 bars to ``02_su_vl_distance.mid``.
"""

import pathlib

import subsequence
from subsequence import sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

PAIRS = [
	("reordered_identical", [60, 64, 67], [67, 60, 64], 0, 0),
	("octave_displaced", [60, 64, 67], [64, 67, 72], 0, 12),
	("triad_vs_seventh", [60, 64, 67], [60, 64, 67, 71], 1, 4),
]

composition = subsequence.Composition(bpm=92, key="C", scale="major", seed=7)
composition.harmony(progression=["Cmaj", "Cmaj", "Cmaj7", "Cmaj"], cycle_beats=4)


@composition.pattern(channel=1, beats=4)
def distance_demo (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Render each compared chord pair sequentially across 16 bars."""

	del chord
	pair_index = (p.cycle // 2) % len(PAIRS)
	_, src, dst, _, _ = PAIRS[pair_index]
	notes = src if p.cycle % 2 == 0 else dst
	for pitch in notes:
		p.note(pitch, beat=0, duration=3.5, velocity=76)


if __name__ == "__main__":

	for name, src, dst, expected_pc, expected_abs in PAIRS:
		dist_pc = su.vl_distance(src, dst, pitch_classes=True)
		dist_abs = su.vl_distance(src, dst, pitch_classes=False)
		print(f"{name:22s} | pc={dist_pc:2d} (expected {expected_pc:2d}) | abs={dist_abs:2d} (expected {expected_abs:2d})")
		assert dist_pc == expected_pc, f"{name}: pitch_classes=True got {dist_pc}, expected {expected_pc}"
		assert dist_abs == expected_abs, f"{name}: pitch_classes=False got {dist_abs}, expected {expected_abs}"

	# Verify empty chord raises ValueError.
	raised = False
	try:
		su.vl_distance([], [60, 64, 67])
	except ValueError:
		raised = True
	assert raised, "Expected ValueError for empty source chord"

	raised_target = False
	try:
		su.vl_distance([60, 64, 67], [])
	except ValueError:
		raised_target = True
	assert raised_target, "Expected ValueError for empty target chord"

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
	print("All assertions passed.")
