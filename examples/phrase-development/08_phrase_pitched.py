"""Didactic example 08 - Phrase.pitched, rhythm, and with_velocity.

Demonstrates chaining ``Phrase.rhythm()``, ``Phrase.pitched(spec)``, and
``Phrase.with_velocity(velocity)`` while preserving segment structure and
onset timing.

Renders 16 bars to ``08_phrase_pitched.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

ORIGINAL_CHANNEL = 1
REPITCHED_CHANNEL = 2
CHORD_CHANNEL = 3

PHRASE = subsequence.Phrase([
	subsequence.motif([1, 3, 5, 3], beats=[0.0, 0.5, 1.5, 3.0], velocities=[94, 68, 82, 62], length=4.0),
	subsequence.motif([4, 2, 1, None], beats=[0.0, 1.0, 2.0, 3.0], velocities=[96, 72, 78, 0], length=4.0),
])
LEVEL = PHRASE.rhythm().pitched(subsequence.Degree(5)).with_velocity(80)

composition = subsequence.Composition(bpm=116, key="C", scale="major", seed=42)
composition.harmony(style="functional_major", cycle_beats=4, key_pull=0.25)


@composition.pattern(channel=ORIGINAL_CHANNEL, beats=4)
def original_part (p: subsequence.PatternBuilder) -> None:

	"""Play the original multi-segment phrase."""

	p.phrase(PHRASE, root=60, fit=0.0)


@composition.pattern(channel=REPITCHED_CHANNEL, beats=4)
def level_part (p: subsequence.PatternBuilder) -> None:

	"""Layer the repitched, level-velocity skeleton an octave above."""

	p.phrase(LEVEL, root=72, fit=0.0)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain gentle C-major chords beneath both phrase layers."""

	p.chord(chord, root=48, count=3, velocity=(46, 58), legato=0.92)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
