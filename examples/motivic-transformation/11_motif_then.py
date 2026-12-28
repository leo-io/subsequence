"""Didactic example 11 - Motif.then, Motif.join, repetition, and Motif.stack.

Focuses on sequential and parallel motif composition:

- ``then(other)`` (``+``): Concatenates ``other`` after ``self``. Note that
  ``a.then(b)`` returns a single flattened ``Motif``, while ``a + b`` returns
  a two-segment ``Phrase`` preserving segmentation (their flattened events and
  total length are identical).
- ``Motif.join(motifs)``: Folds an iterable with ``then()``; ``Motif.join([])``
  equals ``Motif.empty()``.
- ``a * n``: Repeats a motif ``n`` times (length ``n * a.length``).
- ``stack(other)`` (``&``): Parallel event union with ``length = max(...)`` and
  no implicit tiling of the shorter operand.

Renders 16 bars to ``11_motif_then.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

MOTIF_CHANNEL = 1

composition = subsequence.Composition(bpm=120, key="G", scale="major", seed=42)
composition.harmony(style="functional_major", cycle_beats=4, key_pull=0.25)

motif_a = subsequence.Motif.degrees(
	[1, 3],
	beats=[0.0, 1.0],
	velocities=[94, 82],
	durations=[0.8, 0.8],
	length=2.0,
)
motif_b = subsequence.Motif.degrees(
	[5, 4, 3, 2],
	beats=[0.0, 1.0, 2.0, 3.0],
	velocities=[88, 78, 84, 74],
	durations=[0.8, 0.8, 0.8, 0.8],
	length=4.0,
)
original_a = motif_a.events
original_b = motif_b.events

seq_then = motif_a.then(motif_b)
seq_plus = motif_a + motif_b
joined = subsequence.Motif.join([motif_a, motif_b, motif_a])
repeated = motif_a * 3
stacked_method = motif_a.stack(motif_b)
stacked_op = motif_a & motif_b

assert motif_a.events == original_a
assert motif_b.events == original_b

# then() vs + (Phrase.flatten() matches then() exactly, length 6.0).
assert seq_then.length == 6.0
assert seq_plus.flatten() == seq_then

# join() monoid identity and concatenation.
assert subsequence.Motif.join([]) == subsequence.Motif.empty()
assert joined.length == 8.0

# Repetition.
assert repeated.length == 6.0
assert len(repeated.flatten().events) == 3 * len(motif_a.events)

# stack() vs & (length = max(2.0, 4.0) == 4.0, no implicit tiling of motif_a).
assert stacked_method == stacked_op
assert stacked_method.length == 4.0
assert len(stacked_method.events) == len(motif_a.events) + len(motif_b.events)


@composition.pattern(channel=MOTIF_CHANNEL, beats=4)
def combined_line (p: subsequence.PatternBuilder) -> None:

	"""Cycle stacked, sliced joined, and sliced repeated combinations across 16 bars."""

	phase = p.cycle % 4

	if phase == 0:
		p.motif(stacked_method, root=67, fit=0.0)
	elif phase == 1:
		p.motif(joined.slice(0.0, 4.0), root=67, fit=0.0)
	elif phase == 2:
		p.motif(joined.slice(4.0, 8.0), root=67, fit=0.0)
	else:
		p.motif(repeated.flatten().slice(0.0, 4.0), root=67, fit=0.0)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
