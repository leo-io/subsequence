"""Didactic example 07 - Phrase segment-preserving transformations.

Demonstrates ``transpose()``, ``invert()``, ``reverse()``, ``rotate()``,
``stretch()``, ``quantize()``, and ``slice()`` on a 2-segment ``Phrase``,
paired with gentle harmony and bass.

Renders 16 bars to ``07_phrase_transpose.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
COUNTER_CHANNEL = 2
BASS_CHANNEL = 3

BASE = subsequence.Phrase([
	subsequence.motif([1, 3, 5], beats=[0.1, 1.4, 3.0], durations=[0.8, 0.8, 2.5], length=4.0),
	subsequence.motif([6, 5, 3], beats=[0.5, 2.0, 3.0], durations=[0.8, 0.8, 0.8], length=4.0),
])
VARIANTS = [
	BASE,
	BASE.transpose(steps=2),
	BASE.invert(pivot=subsequence.Degree(3)),
	BASE.reverse(),
	BASE.rotate(1.5),
	BASE.quantize(0.5),
]
STRETCHED = BASE.stretch(0.5)
SLICED = BASE.slice(2.0, 6.0)

composition = subsequence.Composition(bpm=112, key="C", scale="major", seed=42)
composition.harmony(style="functional_major", cycle_beats=4, key_pull=0.25)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def transform_part (p: subsequence.PatternBuilder) -> None:

	"""Cycle through the phrase transformations every 2 bars."""

	p.phrase(VARIANTS[(p.cycle // 2) % len(VARIANTS)], root=60, velocity=(70, 88), fit=0.0)


@composition.pattern(channel=COUNTER_CHANNEL, beats=4)
def stretch_slice_part (p: subsequence.PatternBuilder) -> None:

	"""Alternate the diminished and sliced phrases in the upper register."""

	target = STRETCHED if (p.cycle // 2) % 2 == 0 else SLICED
	p.phrase(target, root=72, velocity=(56, 72), fit=0.0)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
