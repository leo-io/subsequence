"""Didactic example 06 - Phrase.flatten and Phrase.stack vertical merging.

Demonstrates ``Phrase.flatten()`` erasing segmentation into a single ``Motif``
and ``Phrase.stack()`` (``&``) vertically merging a phrase with a counterline
of different length without tiling.

Renders 16 bars to ``06_phrase_flatten.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

FLAT_CHANNEL = 1
STACK_CHANNEL = 2
BASS_CHANNEL = 3

PHRASE = subsequence.Phrase([
	subsequence.motif([1, 3, 5, 3], length=4.0),
	subsequence.motif([2, 4, 6, 5], length=4.0),
])
FLAT = PHRASE.flatten()
COUNTER = subsequence.motif([8, 7, 5, 6, 5, 3], beats=[0.0, 2.0, 4.0, 6.0, 8.0, 10.0], length=12.0)
STACKED = PHRASE & COUNTER

composition = subsequence.Composition(bpm=112, key="C", scale="major", seed=42)
composition.harmony(style="functional_major", cycle_beats=4, key_pull=0.25)


@composition.pattern(channel=FLAT_CHANNEL, beats=4)
def flat_part (p: subsequence.PatternBuilder) -> None:

	"""Play the flattened 8-beat motif."""

	p.phrase(FLAT, root=60, velocity=(68, 86), fit=0.0)


@composition.pattern(channel=STACK_CHANNEL, beats=4)
def stack_part (p: subsequence.PatternBuilder) -> None:

	"""Play the stacked 12-beat vertical merge above the 8-beat phrase."""

	p.phrase(STACKED, root=72, velocity=(58, 76), fit=0.0)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
