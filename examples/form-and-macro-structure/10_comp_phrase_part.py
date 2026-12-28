"""Didactic example 10 - comp.phrase_part declarative section-motif consumer.

Focuses on ``Composition.phrase_part()`` (keyword-only signature):

- ``channel``: Required MIDI output channel.
- ``part``: Part label to read from ``section_motifs()`` (default ``None``).
- ``root``: Register anchor for degree resolution (default ``60``).
- ``bars`` / ``beats``: Cycle window length (defaults to 4 beats).
- ``velocity``: Optional override (``int`` or ``(low, high)`` tuple).
- ``fit``: Harmonic fit strength (``0.0`` keeps scale degrees literal;
  ``1.0`` pulls notes onto chord tones).
- ``device`` / ``mirrors``: Optional output routing overrides.

Registers the same bound section part on two channels with contrasting
``bars``/``beats``, ``root``, ``velocity``, and ``fit``, and includes one
unbound section (``"break"``) to demonstrate automatic silence.

Renders 16 bars to ``10_comp_phrase_part.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

UPPER_CHANNEL = 1
LOWER_CHANNEL = 2

BAR1 = subsequence.Motif(
	[
		subsequence.MotifEvent(0.0, subsequence.Degree(1), velocity=80, duration=0.5),
		subsequence.MotifEvent(1.0, subsequence.Degree(3), velocity=82, duration=0.5),
		subsequence.MotifEvent(2.0, subsequence.Degree(5), velocity=86, duration=0.5),
		subsequence.MotifEvent(3.0, subsequence.Degree(6), velocity=84, duration=0.5),
	],
	length=4.0,
)
BAR2 = BAR1.transpose(steps=2)
THEME_PHRASE = BAR1 + BAR2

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
# "break" has no "theme" binding - both phrase_part registrations stay silent.

# Channel 1: 1-bar window, higher root, fixed velocity, literal degrees (fit=0.0).
composition.phrase_part(
	channel=UPPER_CHANNEL,
	part="theme",
	root=72,
	bars=1,
	velocity=96,
	fit=0.0,
)

# Channel 2: 8-beat window, lower root, velocity range tuple, full harmonic fit (fit=1.0).
composition.phrase_part(
	channel=LOWER_CHANNEL,
	part="theme",
	root=48,
	beats=8,
	velocity=(70, 110),
	fit=1.0,
)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
