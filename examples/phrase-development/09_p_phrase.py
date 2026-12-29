"""Didactic example 09 - p.phrase window placement and alignment.

Demonstrates ``PatternBuilder.phrase()`` placing a 16-beat phrase across 4-beat
windows using ``align="pattern"``, ``align="section"`` (restarting on form
section entry), and phase-shifted ``offset=2.0``.

Renders 16 bars to ``09_p_phrase.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

PATTERN_CHANNEL = 1
SECTION_CHANNEL = 2
OFFSET_CHANNEL = 3

LONG_PHRASE = subsequence.Phrase([
	subsequence.motif([1, 2, 3, 5], length=4.0),
	subsequence.motif([6, 5, 3, 2], length=4.0),
	subsequence.motif([4, 3, 2, 1], length=4.0),
	subsequence.motif([5, 4, 2, 1], length=4.0),
])

composition = subsequence.Composition(bpm=112, key="C", scale="major", seed=42)
composition.harmony(style="functional_major", cycle_beats=4, key_pull=0.3)
composition.form([
	subsequence.Section("intro", bars=6),
	subsequence.Section("main", bars=10),
], loop=True)


@composition.pattern(channel=PATTERN_CHANNEL, beats=4)
def pattern_align_part (p: subsequence.PatternBuilder) -> None:

	"""Continuous pattern-aligned phrase traversal."""

	p.phrase(LONG_PHRASE, root=60, velocity=(74, 92), fit=0.0, resolution=16, align="pattern", offset=0.0)


@composition.pattern(channel=SECTION_CHANNEL, beats=4)
def section_align_part (p: subsequence.PatternBuilder) -> None:

	"""Section-aligned phrase restarts at bar 7 ('main')."""

	p.phrase(LONG_PHRASE, root=72, velocity=(62, 80), fit=0.5, align="section", offset=0.0)


@composition.pattern(channel=OFFSET_CHANNEL, beats=4)
def offset_part (p: subsequence.PatternBuilder) -> None:

	"""Phase-shifted pattern-aligned bass line (offset=2.0)."""

	p.phrase(LONG_PHRASE, root=48, velocity=(66, 82), fit=0.0, align="pattern", offset=2.0)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
