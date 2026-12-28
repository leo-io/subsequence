"""Didactic example 04 - Phrase.reroll selective bar regeneration.

Focuses on ``Phrase.reroll()`` and every parameter:

- ``bar``: Single 1-based bar number to reroll.
- ``bars``: Sequence of 1-based bar numbers to reroll.
- ``seed``: Fixes the fresh per-bar random stream. Omitting ``seed=`` emits a
  warning and draws a fresh salt.

Verifies that rerolling preserves rhythm (onsets), durations, velocities,
rests, and the first/last pitched boundary notes inside each rerolled bar,
leaves untouched bars identical, and raises ``ValueError`` on a hand-built
or transformed phrase that carries no recipe.

Renders 16 bars to ``04_phrase_reroll.mid``.
"""

import pathlib
import warnings

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

ORIGINAL_CHANNEL = 1
REROLLED_CHANNEL = 2

# 4-bar phrase with 6 notes per bar so interior notes exist to reroll.
cell = subsequence.motif(
	[1, 2, 3, 5, 4, 3],
	beats=[0.0, 0.5, 1.0, 2.0, 2.5, 3.0],
	velocities=[96, 78, 84, 92, 76, 88],
	durations=[0.4, 0.4, 0.8, 0.4, 0.4, 0.8],
	length=4.0,
)
base = subsequence.Phrase.develop(cell, bars=4, plan=["a", "a", "b", "a"], seed=11)

# Single 1-based bar reroll.
rerolled_bar2 = base.reroll(bar=2, seed=99)

# Verify bar 2 keeps onsets, durations, velocities, and boundary pitches.
orig_seg = base.segments[1]
new_seg = rerolled_bar2.segments[1]
assert [e.beat for e in orig_seg.events] == [e.beat for e in new_seg.events]
assert [e.duration for e in orig_seg.events] == [e.duration for e in new_seg.events]
assert [e.velocity for e in orig_seg.events] == [e.velocity for e in new_seg.events]
assert orig_seg.events[0].pitch == new_seg.events[0].pitch
assert orig_seg.events[-1].pitch == new_seg.events[-1].pitch

# Untouched bars stay identical.
assert base.segments[0] == rerolled_bar2.segments[0]
assert base.segments[2] == rerolled_bar2.segments[2]
assert base.segments[3] == rerolled_bar2.segments[3]

# Group 1-based bar reroll.
rerolled_group = base.reroll(bars=[2, 3], seed=77)
assert base.segments[0] == rerolled_group.segments[0]
assert base.segments[3] == rerolled_group.segments[3]
assert rerolled_group.recipe is not None

# Omitting seed= emits a warning.
with warnings.catch_warnings(record=True) as caught:
	warnings.simplefilter("always")
	_ = base.reroll(bar=2)
	assert any("seed=" in str(w.message) for w in caught)

# Hand-constructed or transformed phrase carries no recipe and raises loudly.
hand_phrase = subsequence.Phrase([cell, cell])
for bad in (hand_phrase, base.transpose(steps=1)):
	try:
		bad.reroll(bar=1, seed=1)
		raise AssertionError("Expected ValueError for recipe-less phrase")
	except ValueError:
		pass

composition = subsequence.Composition(bpm=116, key="D", scale="dorian", seed=42)
composition.harmony(style="dorian_minor", cycle_beats=4, key_pull=0.25)


@composition.pattern(channel=ORIGINAL_CHANNEL, beats=4)
def original_part (p: subsequence.PatternBuilder) -> None:

	"""Play the original developed phrase for reference."""

	p.phrase(base, root=62, fit=0.0)


@composition.pattern(channel=REROLLED_CHANNEL, beats=4)
def rerolled_part (p: subsequence.PatternBuilder) -> None:

	"""Play bar=2 reroll in bars 1-8 and bars=[2, 3] reroll in bars 9-16."""

	if p.cycle < 8:
		p.phrase(rerolled_bar2, root=74, fit=0.0)
	else:
		p.phrase(rerolled_group, root=74, fit=0.0)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
