"""Didactic example 03 - period antecedent-consequent phrase form.

Demonstrates ``subsequence.period(antecedent, cadence, beats_per_bar)``
forming parallel antecedent-consequent periods from both a single ``Motif``
and a multi-bar ``Phrase`` with ``"open"`` and ``"strong"`` closes.

Renders 16 bars to ``03_period.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

MOTIF_CHANNEL = 1
PHRASE_CHANNEL = 2
BASS_CHANNEL = 3

MOTIF_ANT = subsequence.motif([3, 4, 5, 1, None, 6, 5, 4], length=8.0)
P_MOTIF_OPEN = subsequence.period(MOTIF_ANT, cadence="open", beats_per_bar=4.0)
P_MOTIF_STRONG = subsequence.period(MOTIF_ANT, cadence="strong", beats_per_bar=4.0)

PHRASE_ANT = subsequence.Phrase([
	subsequence.motif([1, 2, 3, 5], length=4.0),
	subsequence.motif([4, 3, 2, 3], length=4.0),
])
P_PHRASE_OPEN = subsequence.period(PHRASE_ANT, cadence="open", beats_per_bar=4.0)
P_PHRASE_STRONG = subsequence.period(PHRASE_ANT, cadence="strong", beats_per_bar=4.0)

composition = subsequence.Composition(bpm=108, key="F", scale="major", seed=42)
composition.form([
	subsequence.Section("open_periods", bars=8),
	subsequence.Section("strong_periods", bars=8),
], loop=True)
composition.harmony(style="functional_major", cycle_beats=4, key_pull=0.25)


@composition.pattern(channel=MOTIF_CHANNEL, beats=4)
def motif_period_part (p: subsequence.PatternBuilder) -> None:

	"""Play the Motif-based period across open and strong sections."""

	strong = p.section is not None and p.section.name == "strong_periods"
	p.phrase(P_MOTIF_STRONG if strong else P_MOTIF_OPEN, root=65, velocity=(74, 92), fit=0.0)


@composition.pattern(channel=PHRASE_CHANNEL, beats=4)
def phrase_period_part (p: subsequence.PatternBuilder) -> None:

	"""Play the Phrase-based period an octave below."""

	strong = p.section is not None and p.section.name == "strong_periods"
	p.phrase(P_PHRASE_STRONG if strong else P_PHRASE_OPEN, root=53, velocity=(60, 76), fit=0.0)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
