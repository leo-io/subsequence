"""Didactic example 05 - Phrase.replace immutable segment substitution.

Focuses on ``Phrase.replace(position, motif)``:

- ``position``: 1-based segment index to substitute.
- ``motif``: Replacement ``Motif`` (equal length or longer/shorter).

Starts from a 4-segment phrase (each 4 beats, total ``16.0``), replaces
``position=1`` with an equal-length 4-beat motif, then replaces
``position=4`` and separately ``position=2`` with a longer 6-beat motif,
tracking shifted start offsets of subsequent segments and total
``.length == 18.0``. Asserts immutability of the original phrase.

Renders 16 bars to ``05_phrase_replace.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

ORIGINAL_CHANNEL = 1
REPLACED_CHANNEL = 2

seg_a = subsequence.motif([1, 2, 3, 5], length=4.0)
seg_b = subsequence.motif([5, 4, 3, 2], length=4.0)
seg_c = subsequence.motif([3, 5, 6, 5], length=4.0)
seg_d = subsequence.motif([4, 3, 2, 1], length=4.0)
original = subsequence.Phrase([seg_a, seg_b, seg_c, seg_d])
assert original.length == 16.0

# Replace position=1 with an equal-length 4-beat motif.
alt_4 = subsequence.motif([8, 7, 5, 3], length=4.0)
rep_pos1 = original.replace(1, alt_4)
assert rep_pos1.length == 16.0
assert rep_pos1.segments[0] == alt_4
assert rep_pos1.segments[1:] == original.segments[1:]

# Replace position=4 with a longer 6-beat motif.
alt_6 = subsequence.motif([1, 3, 5, 6, 5, 3], length=6.0)
rep_pos4 = original.replace(4, alt_6)
assert rep_pos4.length == 18.0
assert sum(s.length for s in rep_pos4.segments[:3]) == 12.0

# Replace position=2 with the longer 6-beat motif; segments 3 and 4 shift by +2 beats.
rep_pos2 = original.replace(2, alt_6)
assert rep_pos2.length == 18.0
offsets_pos2 = [sum(s.length for s in rep_pos2.segments[:i]) for i in range(4)]
assert offsets_pos2 == [0.0, 4.0, 10.0, 14.0]

# Immutability: original stays unchanged.
assert original.length == 16.0
assert original.segments == (seg_a, seg_b, seg_c, seg_d)

composition = subsequence.Composition(bpm=112, key="C", scale="major", seed=42)
composition.harmony(style="functional_major", cycle_beats=4, key_pull=0.25)


@composition.pattern(channel=ORIGINAL_CHANNEL, beats=4)
def original_part (p: subsequence.PatternBuilder) -> None:

	"""Play the original 16-beat phrase."""

	p.phrase(original, root=60, fit=0.0)


@composition.pattern(channel=REPLACED_CHANNEL, beats=4)
def replaced_part (p: subsequence.PatternBuilder) -> None:

	"""Play position=1 replacement in bars 1-8 and position=2 6-beat replacement in bars 9-16."""

	if p.cycle < 8:
		p.phrase(rep_pos1, root=72, fit=0.0)
	else:
		p.phrase(rep_pos2, root=72, fit=0.0)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
