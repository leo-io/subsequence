"""Didactic example 10 - comp.phrase_part declarative section-motif consumer.

Demonstrates ``Composition.phrase_part()`` consuming a section-bound
``"theme"`` part on two channels with contrasting register, window length,
velocity shaping, and harmonic ``fit``, staying silent during the unbound
``"break"`` section.

Renders 16 bars to ``10_comp_phrase_part.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

UPPER_CHANNEL = 1
LOWER_CHANNEL = 2
CHORD_CHANNEL = 3

BAR1 = subsequence.Motif([
	subsequence.MotifEvent(0.0, subsequence.Degree(1), velocity=80, duration=0.5),
	subsequence.MotifEvent(1.0, subsequence.Degree(3), velocity=82, duration=0.5),
	subsequence.MotifEvent(2.0, subsequence.Degree(5), velocity=86, duration=0.5),
	subsequence.MotifEvent(3.0, subsequence.Degree(6), velocity=84, duration=0.5),
], length=4.0)
THEME_PHRASE = BAR1 + BAR1.transpose(steps=2)

composition = subsequence.Composition(bpm=120, key="E", scale="minor", seed=88)
composition.form([
	subsequence.Section("verse", 8, energy=0.55),
	subsequence.Section("break", 4, energy=0.3),
	subsequence.Section("chorus", 4, energy=0.9),
], at_end="stop")
composition.section_chords("verse", ["i", "VI", "III", "VII"])
composition.section_chords("break", ["iv", "V"])
composition.section_chords("chorus", ["i", "iv", "V", "i"])
composition.section_motifs("verse", THEME_PHRASE, part="theme")
composition.section_motifs("chorus", THEME_PHRASE.reverse(), part="theme")

composition.phrase_part(channel=UPPER_CHANNEL, part="theme", root=72, bars=1, velocity=(78, 94), fit=0.0)
composition.phrase_part(channel=LOWER_CHANNEL, part="theme", root=48, beats=8, velocity=(66, 98), fit=1.0)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain gentle E-minor harmony across all sections."""

	p.chord(chord, root=48, count=3, velocity=(46, 58), legato=0.92)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
