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

BASE_MOTIF = subsequence.Motif.generate(
	rhythm=[0.0, 1.0, 2.0, 3.0],
	length=4.0,
	scale="major",
	contour="arch",
	pins={1: 1},
	seed=42,
)
LONG_PHRASE = subsequence.Phrase.develop(BASE_MOTIF, bars=4, plan=["a", "b", "c", "d"], seed=42)

composition = subsequence.Composition(bpm=112, key="C", scale="major", seed=42)
composition.harmony(style="functional_major", cycle_beats=4, key_pull=0.3)
composition.form([
	subsequence.Section("intro", bars=6),
	subsequence.Section("main", bars=10),
], loop=True)


@composition.pattern(channel=PATTERN_CHANNEL, beats=4)
def pattern_align_part (p):

	"""Continuous pattern-aligned phrase traversal."""

	p.phrase(LONG_PHRASE, root=60, velocity=(74, 92), fit=0.0, resolution=16, align="pattern", offset=0.0)


@composition.pattern(channel=SECTION_CHANNEL, beats=4)
def section_align_part (p):

	"""Section-aligned phrase restarts at bar 7 ('main')."""

	p.phrase(LONG_PHRASE, root=72, velocity=(62, 80), fit=0.5, align="section", offset=0.0)


@composition.pattern(channel=OFFSET_CHANNEL, beats=4)
def offset_part (p):

	"""Phase-shifted pattern-aligned bass line (offset=2.0)."""

	p.phrase(LONG_PHRASE, root=48, velocity=(66, 82), fit=0.0, align="pattern", offset=2.0)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
