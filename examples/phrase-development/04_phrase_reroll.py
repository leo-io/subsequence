"""Didactic example 04 - Phrase.reroll selective bar regeneration.

Demonstrates ``Phrase.reroll(bar=..., seed=...)`` and
``Phrase.reroll(bars=[...], seed=...)`` regenerating selected interior bars
while preserving rhythm, durations, velocities, and boundary notes.

Renders 16 bars to ``04_phrase_reroll.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

ORIGINAL_CHANNEL = 1
REROLLED_CHANNEL = 2
CHORD_CHANNEL = 3

CELL = subsequence.motif(
	[1, 2, 3, 5, 4, 3],
	beats=[0.0, 0.5, 1.0, 2.0, 2.5, 3.0],
	velocities=[94, 76, 82, 90, 74, 86],
	durations=[0.4, 0.4, 0.8, 0.4, 0.4, 0.8],
	length=4.0,
)
BASE = subsequence.Phrase.develop(CELL, bars=4, plan=["a", "a", "b", "a"], seed=11)
REROLLED_BAR2 = BASE.reroll(bar=2, seed=99)
REROLLED_GROUP = BASE.reroll(bars=[2, 3], seed=77)

composition = subsequence.Composition(bpm=116, key="D", scale="dorian", seed=42)
composition.form([
	subsequence.Section("single_reroll", bars=8),
	subsequence.Section("group_reroll", bars=8),
], loop=True)
composition.harmony(style="dorian_minor", cycle_beats=4, key_pull=0.25)


@composition.pattern(channel=ORIGINAL_CHANNEL, beats=4)
def original_part (p: subsequence.PatternBuilder) -> None:

	"""Play the original developed phrase as reference."""

	p.phrase(BASE, root=62, velocity=(68, 84), fit=0.0)


@composition.pattern(channel=REROLLED_CHANNEL, beats=4)
def rerolled_part (p: subsequence.PatternBuilder) -> None:

	"""Layer the bar-2 reroll, then the bars-[2, 3] reroll an octave above."""

	in_group = p.section is not None and p.section.name == "group_reroll"
	p.phrase(REROLLED_GROUP if in_group else REROLLED_BAR2, root=74, velocity=(64, 82), fit=0.0)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain gentle D-dorian chords framing the rerolled variants."""

	p.chord(chord, root=48, count=3, velocity=(46, 58), legato=0.92)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
