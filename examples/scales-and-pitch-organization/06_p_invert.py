"""Didactic example 06 - p.invert chromatic reflection around a pivot.

Focuses exclusively on ``PatternBuilder.invert()`` and its parameter:

- ``pivot``: Integer MIDI pitch axis (default ``60``, middle C). Each note
  is reflected chromatically as ``new_pitch = 2 * pivot - old_pitch``. A note
  sitting **on** the pivot maps to itself (``60 -> 60``).

Because chromatic reflection is an exact involution (when no pitches clamp
outside ``0..127``), applying ``p.invert(pivot=60)`` twice recovers the
original phrase verbatim.

Renders 16 bars to ``06_p_invert.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

PHRASE_CHANNEL = 1
PIVOT_CHANNEL = 2

PIVOT = 60
SOURCE_PHRASE = [60, 64, 67, 62, 55, 57, 60, 71]

composition = subsequence.Composition(bpm=112, key="C", scale="ionian", seed=42)


@composition.pattern(channel=PHRASE_CHANNEL, beats=4)
def inverted_phrase (p: subsequence.PatternBuilder) -> None:

	"""Compare original, single inversion, and double inversion (involution)."""

	for i, pitch in enumerate(SOURCE_PHRASE):
		p.note(pitch, beat=i * 0.5, duration=0.4, velocity=86 if pitch == PIVOT else 74)

	phase = p.cycle // 4
	if phase == 0:
		# Original phrase.
		placed = [n.pitch for pulse in sorted(p._pattern.steps) for n in p._pattern.steps[pulse].notes]
		assert placed == SOURCE_PHRASE
	elif phase == 1:
		# Single inversion around pivot=60.
		p.invert(pivot=PIVOT)
		placed = [n.pitch for pulse in sorted(p._pattern.steps) for n in p._pattern.steps[pulse].notes]
		assert placed == [2 * PIVOT - pitch for pitch in SOURCE_PHRASE]
		assert placed[0] == PIVOT and placed[6] == PIVOT
	elif phase == 2:
		# Double inversion recovers the exact source pitches.
		p.invert(pivot=PIVOT)
		p.invert(pivot=PIVOT)
		placed = [n.pitch for pulse in sorted(p._pattern.steps) for n in p._pattern.steps[pulse].notes]
		assert placed == SOURCE_PHRASE
	else:
		# Alternate original and inverted bar by bar.
		if p.cycle % 2 == 1:
			p.invert(pivot=PIVOT)


@composition.pattern(channel=PIVOT_CHANNEL, beats=4)
def pivot_drone (p: subsequence.PatternBuilder) -> None:

	"""Hold the pivot note (middle C, MIDI 60) softly as an audible mirror axis."""

	p.note(PIVOT, beat=0.0, duration=3.5, velocity=50)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
