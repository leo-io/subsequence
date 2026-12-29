"""Didactic example 02 - sentence classical phrase form.

Demonstrates ``subsequence.sentence(motif, bars, cadence, seed,
beats_per_bar)`` building 4-bar and 8-bar classical sentences (idea, idea,
continuation, cadential close) with ``"open"`` and ``"strong"`` endings.

Renders 16 bars to ``02_sentence.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

OPEN_CHANNEL = 1
STRONG_CHANNEL = 2
CHORD_CHANNEL = 3

IDEA = subsequence.motif([5, 6, 5, 3, None, 1, 2, 3], beats=[0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5], length=4.0)
SENT_OPEN_4 = subsequence.sentence(IDEA, bars=4, cadence="open", seed=11, beats_per_bar=4.0)
SENT_STRONG_4 = subsequence.sentence(IDEA, bars=4, cadence="strong", seed=11, beats_per_bar=4.0)
SENT_OPEN_8 = subsequence.sentence(IDEA, bars=8, cadence="open", seed=11, beats_per_bar=4.0)
SENT_STRONG_8 = subsequence.sentence(IDEA, bars=8, cadence="strong", seed=11, beats_per_bar=4.0)

composition = subsequence.Composition(bpm=112, key="G", scale="major", seed=42)
composition.form([
	subsequence.Section("four_bar", bars=8),
	subsequence.Section("eight_bar", bars=8),
], loop=True)
composition.harmony(style="functional_major", cycle_beats=4, key_pull=0.25)


@composition.pattern(channel=OPEN_CHANNEL, beats=4)
def open_sentence_part (p: subsequence.PatternBuilder) -> None:

	"""Play the open-cadence sentence in the upper register."""

	in_eight = p.section is not None and p.section.name == "eight_bar"
	p.phrase(SENT_OPEN_8 if in_eight else SENT_OPEN_4, root=67, velocity=(74, 92), fit=0.0)


@composition.pattern(channel=STRONG_CHANNEL, beats=4)
def strong_sentence_part (p: subsequence.PatternBuilder) -> None:

	"""Play the strong-cadence sentence an octave below."""

	in_eight = p.section is not None and p.section.name == "eight_bar"
	p.phrase(SENT_STRONG_8 if in_eight else SENT_STRONG_4, root=55, velocity=(62, 78), fit=0.0)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain gentle G-major chords beneath the classical sentences."""

	p.chord(chord, root=48, count=3, velocity=(46, 58), legato=0.92)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
