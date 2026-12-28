"""Didactic example 01 - Phrase.develop thematic growth and plans.

Focuses on ``Phrase.develop()`` and every parameter:

- ``motif``: Source ``Motif`` whose length tiles into ``bars / len(units)``
  bars (at ``beats_per_bar`` beats per bar).
- ``bars``: Total phrase length in bars (must divide evenly by the unit count).
- ``plan``: A list of unit labels (``["a", "a", "b", "a"]``) or a known recipe
  name (``"call_response"``). Spec note: the spec asks to compare ``bars=4`` vs
  ``bars=8`` with default ``plan=None``, but the real API requires ``plan=``
  and raises ``ValueError`` when ``plan=None`` or when given a bare letter
  string such as ``"aaba"``.
- ``seed``: Fixes the random stream for generated contrast units so repeated
  calls produce identical phrases.
- ``beats_per_bar``: Bar size in beats (``4.0`` by default; ``3.0`` for 3/4
  metre with a 3-beat motif).

Renders 16 bars to ``01_phrase_develop.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

DEFAULT_RECIPE_CHANNEL = 1
LABEL_PLAN_CHANNEL = 2
WALTZ_CHANNEL = 3

# 1-bar (4-beat) source motif in 4/4 time.
cell = subsequence.motif([1, 2, 3, 5, 3, 2, 1, None], beats=[0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5], length=4.0)
assert cell.length == 4.0

# Confirm plan=None and bare letter string "aaba" raise ValueError.
try:
	subsequence.Phrase.develop(cell, bars=4, plan=None, seed=11)
	raise AssertionError("Expected ValueError for plan=None")
except ValueError:
	pass

try:
	subsequence.Phrase.develop(cell, bars=4, plan="aaba", seed=11)
	raise AssertionError("Expected ValueError for bare letter string plan='aaba'")
except ValueError:
	pass

# (1) bars=4 vs bars=8 using a known recipe name ("call_response" has 4 units).
cr_4 = subsequence.Phrase.develop(cell, bars=4, plan="call_response", seed=11)
cr_8 = subsequence.Phrase.develop(cell, bars=8, plan="call_response", seed=11)
assert len(cr_4.segments) == 4 and cr_4.length == 16.0
assert len(cr_8.segments) == 4 and cr_8.length == 32.0
assert cr_4.recipe is not None and cr_8.recipe is not None

# (2) Explicit label list plan=["a", "a", "b", "a"].
aaba = subsequence.Phrase.develop(cell, bars=4, plan=["a", "a", "b", "a"], seed=11)
assert len(aaba.segments) == 4 and aaba.length == 16.0
assert aaba.segments[0] == aaba.segments[1] == aaba.segments[3]
assert aaba.segments[2] != aaba.segments[0]
assert aaba.recipe is not None

# (3) Named recipe "call_response" with determinism check.
cr_repeat = subsequence.Phrase.develop(cell, bars=4, plan="call_response", seed=11)
assert cr_4.segments == cr_repeat.segments

# (4) 3/4 waltz motif at beats_per_bar=3.0 (matching 3-beat motif).
waltz_cell = subsequence.motif([5, 3, 1, 2, 3, None], beats=[0.0, 0.5, 1.0, 1.5, 2.0, 2.5], length=3.0)
waltz_a = subsequence.Phrase.develop(waltz_cell, bars=4, plan=["a", "a", "b", "a"], seed=23, beats_per_bar=3.0)
waltz_b = subsequence.Phrase.develop(waltz_cell, bars=4, plan=["a", "a", "b", "a"], seed=23, beats_per_bar=3.0)
assert waltz_a.length == 12.0
assert waltz_a.segments == waltz_b.segments
assert waltz_a.recipe is not None

composition = subsequence.Composition(bpm=116, key="C", scale="major", seed=42)
composition.harmony(style="functional_major", cycle_beats=4, key_pull=0.3)


@composition.pattern(channel=DEFAULT_RECIPE_CHANNEL, beats=4)
def call_response_part (p: subsequence.PatternBuilder) -> None:

	"""Play the 4-bar call_response phrase for bars 1-8, then the 8-bar expansion."""

	if p.cycle < 8:
		p.phrase(cr_4, root=60, fit=0.0)
	else:
		p.phrase(cr_8, root=60, fit=0.0)


@composition.pattern(channel=LABEL_PLAN_CHANNEL, beats=4)
def label_plan_part (p: subsequence.PatternBuilder) -> None:

	"""Play the explicit ['a', 'a', 'b', 'a'] phrase."""

	p.phrase(aaba, root=48, fit=0.0)


@composition.pattern(channel=WALTZ_CHANNEL, beats=4)
def waltz_part (p: subsequence.PatternBuilder) -> None:

	"""Play the 3-beat-per-bar developed phrase overlaid across the 4/4 grid."""

	p.phrase(waltz_a, root=72, fit=0.0)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
