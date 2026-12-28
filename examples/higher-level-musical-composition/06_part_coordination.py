"""Higher-level musical composition example 06 - part coordination and hocketing.

Support: **Custom**. Demonstrates how Subsequence's native coordination
primitives (``comp.layer``, ``p.data``, ``p.memory``, ``p.energy``,
``min_energy``) compose into hocketing and call-response orchestration without
a dedicated orchestrator API.

Patterns coordinated:

- ``foundation`` and ``reply`` layered via ``comp.layer(...)`` on channel 1:
  ``foundation`` publishes its occupied 16th-note step indices into
  ``p.data["occupied"]``; ``reply`` fills only unoccupied steps and stores
  its last rhythmic cell in ``p.memory["last_reply"]`` to avoid repeating the
  exact same cell consecutively.
- ``colour_voice`` registered separately on channel 2 with
  ``min_energy=0.7`` so it enters only during the high-energy section.

Renders 16 bars to ``06_part_coordination.mid`` and asserts zero step
collisions between ``foundation`` and ``reply``.
"""

import pathlib
from typing import List, Set, Tuple

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

HOCKET_CHANNEL = 1
COLOUR_CHANNEL = 2

composition = subsequence.Composition(bpm=118, key="A", scale="minor", seed=6)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.35)

composition.form([
	subsequence.Section("sparse", bars=8, energy=0.45),
	subsequence.Section("full", bars=8, energy=0.85),
])
composition.energy({"sparse": 0.45, "full": 0.85})

FOUNDATION_CELLS: List[List[int]] = [
	[0, 3, 6, 10, 12],
	[0, 4, 8, 12],
]
REPLY_CANDIDATES: List[Tuple[int, ...]] = [
	(2, 5, 9, 14),
	(1, 5, 11, 15),
	(2, 7, 11, 14),
]

collision_count = 0


def foundation (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Publish occupied step indices into p.data['occupied'] and place bass notes."""

	steps = FOUNDATION_CELLS[p.bar % len(FOUNDATION_CELLS)]
	occupied: Set[int] = set(steps)
	p.data["occupied"] = occupied

	root_note = chord.root_note(45)
	for step in steps:
		p.note(root_note, beat=step * 0.25, velocity=94, duration=0.2)


def reply (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Fill only unoccupied steps and avoid repeating the previous reply cell."""

	global collision_count
	occupied: Set[int] = p.data.get("occupied", set())
	last_reply: Tuple[int, ...] = p.memory.get("last_reply", ())

	chosen: Tuple[int, ...] = ()
	for cand in REPLY_CANDIDATES:
		filtered = tuple(s for s in cand if s not in occupied)
		if filtered and filtered != last_reply:
			chosen = filtered
			break

	if not chosen:
		chosen = tuple(s for s in range(16) if s not in occupied)[:3]

	# Track collisions defensively for assertion.
	collision_count += len(occupied.intersection(chosen))
	p.memory["last_reply"] = chosen

	tones = chord.tones(root=60, count=3)
	for idx, step in enumerate(chosen):
		p.note(tones[idx % len(tones)], beat=step * 0.25, velocity=78, duration=0.2)


composition.layer(foundation, reply, channel=HOCKET_CHANNEL, beats=4)


@composition.pattern(channel=COLOUR_CHANNEL, beats=4, min_energy=0.7)
def colour_voice (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Third colour voice gated by min_energy=0.7 (enters only in 'full' section)."""

	tones = chord.tones(root=72, count=3)
	p.note(tones[-1], beat=0.0, velocity=68, duration=3.5)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
	assert collision_count == 0, f"Detected {collision_count} step collisions."
