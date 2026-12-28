"""Didactic example 06 - Phrase.flatten and Phrase.stack vertical merging.

Focuses on ``Phrase.flatten()`` and ``Phrase.stack()`` (and the ``&`` operator):

- ``flatten() -> Motif``: Erases segmentation into a single ``Motif`` with
  identical event count and total length (monoid homomorphism onto ``then``).
- ``stack(other: Motif or Phrase) -> Motif``: Flattens both operands and
  merges them vertically into a single ``Motif`` whose length is
  ``max(self.length, other.length)`` with no tiling.
- ``&`` operator: Shorthand for ``stack()``.

Renders 16 bars to ``06_phrase_flatten.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

FLAT_CHANNEL = 1
STACK_CHANNEL = 2

seg_1 = subsequence.motif([1, 3, 5, 3], length=4.0)
seg_2 = subsequence.motif([2, 4, 6, 5], length=4.0)
ph = subsequence.Phrase([seg_1, seg_2])

# flatten() erases segmentation while preserving event count and length.
flat = ph.flatten()
assert isinstance(flat, subsequence.Motif)
assert flat.length == ph.length == 8.0
assert len(flat.events) == sum(len(s.events) for s in ph.segments)

# Stack with a second Motif of a different length (12 beats vs 8 beats).
counter = subsequence.motif([8, 7, 5, 6, 5, 3], beats=[0.0, 2.0, 4.0, 6.0, 8.0, 10.0], length=12.0)
stacked = ph.stack(counter)
stacked_op = ph & counter

assert isinstance(stacked, subsequence.Motif)
assert stacked.length == max(ph.length, counter.length) == 12.0
assert len(stacked.events) == len(flat.events) + len(counter.events)
assert stacked == stacked_op

composition = subsequence.Composition(bpm=112, key="C", scale="major", seed=42)
composition.harmony(style="functional_major", cycle_beats=4, key_pull=0.25)


@composition.pattern(channel=FLAT_CHANNEL, beats=4)
def flat_part (p: subsequence.PatternBuilder) -> None:

	"""Play the flattened 8-beat motif."""

	p.phrase(flat, root=60, fit=0.0)


@composition.pattern(channel=STACK_CHANNEL, beats=4)
def stack_part (p: subsequence.PatternBuilder) -> None:

	"""Play the stacked 12-beat motif (8-beat phrase + 12-beat counterline, no tiling)."""

	p.phrase(stacked, root=72, fit=0.0)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
