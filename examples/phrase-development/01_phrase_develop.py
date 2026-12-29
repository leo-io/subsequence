"""Didactic example 01 - Phrase.develop thematic growth and plans.

Demonstrates ``Phrase.develop(motif, bars, plan, seed, beats_per_bar)``
growing a 1-bar cell into a 4-bar ``"call_response"`` recipe, an 8-bar
expansion, an explicit ``["a", "a", "b", "a"]`` plan, and a 3-beat-per-bar
waltz phrase over C-major harmony and bass.

Renders 16 bars to ``01_phrase_develop.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
LABEL_CHANNEL = 2
WALTZ_CHANNEL = 3
BASS_CHANNEL = 4

CELL = subsequence.motif([1, 2, 3, 5, 3, 2, 1, None], beats=[0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5], length=4.0)
CR_4 = subsequence.Phrase.develop(CELL, bars=4, plan="call_response", seed=11)
CR_8 = subsequence.Phrase.develop(CELL, bars=8, plan="call_response", seed=11)
AABA = subsequence.Phrase.develop(CELL, bars=4, plan=["a", "a", "b", "a"], seed=11)

WALTZ_CELL = subsequence.motif([5, 3, 1, 2, 3, None], beats=[0.0, 0.5, 1.0, 1.5, 2.0, 2.5], length=3.0)
WALTZ_PHRASE = subsequence.Phrase.develop(WALTZ_CELL, bars=4, plan=["a", "a", "b", "a"], seed=23, beats_per_bar=3.0)

composition = subsequence.Composition(bpm=116, key="C", scale="major", seed=42)
composition.form([
	subsequence.Section("four_bar_recipe", bars=8),
	subsequence.Section("eight_bar_expansion", bars=8),
], loop=True)
composition.harmony(style="functional_major", cycle_beats=4, key_pull=0.3)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def call_response_part (p: subsequence.PatternBuilder) -> None:

	"""Switch from the 4-bar call_response recipe to the 8-bar expansion."""

	in_eight = p.section is not None and p.section.name == "eight_bar_expansion"
	p.phrase(CR_8 if in_eight else CR_4, root=60, velocity=(74, 92), fit=0.0)


@composition.pattern(channel=LABEL_CHANNEL, beats=4)
def label_plan_part (p: subsequence.PatternBuilder) -> None:

	"""Layer the explicit ['a', 'a', 'b', 'a'] phrase in a lower register."""

	p.phrase(AABA, root=48, velocity=(58, 72), fit=0.0)


@composition.pattern(channel=WALTZ_CHANNEL, beats=4)
def waltz_part (p: subsequence.PatternBuilder) -> None:

	"""Float the 3-beat-per-bar waltz development in an upper register."""

	p.phrase(WALTZ_PHRASE, root=72, velocity=(52, 68), fit=0.0)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
