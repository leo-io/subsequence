"""Didactic example 03 - intervals.scale_pitch_classes pitch-class lookup.

Focuses exclusively on ``subsequence.intervals.scale_pitch_classes()``:

- ``key_pc``: Integer tonic pitch class in ``0..11`` (``C=0, C#=1, ..., B=11``).
  Note that this is an **integer**, NOT a note-name string (unlike
  ``scale_notes(key: str)``).
- ``mode``: Named scale or mode string (default ``"ionian"``).

Compares:
1. Two modes on one tonic: ``(0, "ionian")`` vs ``(0, "phrygian")``.
2. One mode on two tonics: ``(0, "dorian")`` vs ``(5, "dorian")``.

Asserts modulo-12 set equality against ``scale_notes(key, mode, low=0, high=11)``.

Renders 16 bars to ``03_intervals_scale_pitch_classes.mid``.
"""

import pathlib

import subsequence
from subsequence import intervals

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

UPPER_CHANNEL = 1
BASS_CHANNEL = 2

c_ionian_pcs = intervals.scale_pitch_classes(0, "ionian")
c_phrygian_pcs = intervals.scale_pitch_classes(0, "phrygian")
c_dorian_pcs = intervals.scale_pitch_classes(0, "dorian")
f_dorian_pcs = intervals.scale_pitch_classes(5, "dorian")

# Verify modulo-12 set equality against scale_notes(key, mode, low=0, high=11).
for key_name, key_pc, mode, pcs in [
	("C", 0, "ionian", c_ionian_pcs),
	("C", 0, "phrygian", c_phrygian_pcs),
	("C", 0, "dorian", c_dorian_pcs),
	("F", 5, "dorian", f_dorian_pcs),
]:
	from_scale_notes = sorted({p % 12 for p in subsequence.scale_notes(key_name, mode, low=0, high=11)})
	assert sorted(pcs) == from_scale_notes, f"Mismatch for {key_name} {mode}: {pcs} != {from_scale_notes}"

# Confirm expected pitch-class sets.
assert sorted(c_ionian_pcs) == [0, 2, 4, 5, 7, 9, 11]
assert sorted(c_phrygian_pcs) == [0, 1, 3, 5, 7, 8, 10]
assert sorted(c_dorian_pcs) == [0, 2, 3, 5, 7, 9, 10]
assert sorted(f_dorian_pcs) == [0, 2, 3, 5, 7, 8, 10]

PHASES = [
	(0, c_ionian_pcs),
	(0, c_phrygian_pcs),
	(0, c_dorian_pcs),
	(5, f_dorian_pcs),
]

composition = subsequence.Composition(bpm=112, key="C", scale="ionian", seed=42)


@composition.pattern(channel=UPPER_CHANNEL, beats=4)
def pitch_class_line (p: subsequence.PatternBuilder) -> None:

	"""Cycle through all four (key_pc, mode) pitch-class collections every 4 bars."""

	_, pcs = PHASES[(p.cycle // 4) % 4]
	ordered = sorted(pcs)
	for i, pc in enumerate(ordered):
		p.note(60 + pc, beat=i * 0.5, duration=0.42, velocity=86 if i == 0 else 72)
	p.note(72 + ordered[0], beat=len(ordered) * 0.5, duration=0.45, velocity=78)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def tonic_pedal (p: subsequence.PatternBuilder) -> None:

	"""Hold the integer tonic pitch class in octave 3."""

	key_pc, _ = PHASES[(p.cycle // 4) % 4]
	p.note(48 + key_pc, beat=0.0, duration=3.5, velocity=68)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
