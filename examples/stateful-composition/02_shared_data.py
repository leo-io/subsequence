"""Didactic example 02 - comp.data and p.data shared composition state.

Focuses exclusively on ``composition.data`` and ``PatternBuilder.data``:

- ``comp.data`` / ``p.data``: Both refer to the exact same composition-wide
  ``Dict[str, Any]``. Values published by one pattern are immediately visible
  to every other pattern.

Initialises ``comp.data["steps"] = []`` before registering patterns to avoid
a ``KeyError`` on cycle 0. Pattern ``pattern_a`` writes its occupied sixteenth
note steps to ``p.data["steps"]``, and ``pattern_b`` reads those steps to fill
only the exact complement (``[i for i in range(16) if i not in used]``).

Renders 16 bars to ``02_shared_data.mid``.
"""

import pathlib
import typing

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

PATTERN_A_CHANNEL = 1
PATTERN_B_CHANNEL = 2

STEP_SETS: typing.List[typing.List[int]] = [
	[0, 3, 6, 8, 12, 14],
	[0, 2, 4, 7, 10, 13],
	[1, 4, 6, 9, 11, 15],
	[0, 3, 5, 8, 10, 12, 15],
]

overlaps: typing.List[typing.Set[int]] = []

composition = subsequence.Composition(bpm=120, key="D", scale="minor", seed=42)
# Initialise shared key before registering patterns so cycle 0 never hits KeyError.
composition.data["steps"] = []


@composition.pattern(channel=PATTERN_A_CHANNEL, steps=16, step_duration=0.25)
def pattern_a (p: subsequence.PatternBuilder) -> None:

	"""Publish occupied steps to shared p.data for pattern_b to complement."""

	assert p.data is composition.data

	used = list(STEP_SETS[p.cycle % len(STEP_SETS)])
	p.data["steps"] = used

	for step in used:
		p.note(62 + (step % 5) * 2, beat=step * 0.25, duration=0.18, velocity=92)


@composition.pattern(channel=PATTERN_B_CHANNEL, steps=16, step_duration=0.25)
def pattern_b (p: subsequence.PatternBuilder) -> None:

	"""Fill only the complement steps not occupied by pattern_a."""

	assert p.data is composition.data

	used = p.data["steps"]
	complement = [i for i in range(16) if i not in used]
	overlaps.append(set(used) & set(complement))

	for step in complement:
		p.note(50 + (step % 4) * 3, beat=step * 0.25, duration=0.16, velocity=68)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)

	assert len(overlaps) >= 16
	assert all(len(s) == 0 for s in overlaps)

	print(f"Verified zero step overlap across {len(overlaps)} built cycles (16 rendered bars).")
	print(f"Final shared steps: {composition.data['steps']}")
