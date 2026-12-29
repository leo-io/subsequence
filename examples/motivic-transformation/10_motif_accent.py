"""Didactic example 10 - Motif.accent and Motif.with_velocity dynamics.

Demonstrates ``Motif.accent(beat, amount)`` selectively boosting or softening
notes (including simultaneous dyads) and ``Motif.with_velocity(velocity)``
replacing dynamics globally with fixed values or ``(low, high)`` tuples.

Renders 16 bars to ``10_motif_accent.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

MOTIF_CHANNEL = 1
CHORD_CHANNEL = 2
BASS_CHANNEL = 3

composition = subsequence.Composition(bpm=116, key="C", scale="major", seed=42)
composition.harmony(style="functional_major", cycle_beats=4, key_pull=0.25)

BASE = subsequence.Motif.degrees(
	[1, 3, 5, 4, 2],
	beats=[0.0, 1.0, 2.0, 3.0, 3.5],
	velocities=[76, 98, 52, 78, 72],
	durations=[0.8, 0.8, 0.8, 0.4, 0.4],
	length=4.0,
)
SOURCE = BASE & subsequence.Motif.degrees([5], beats=[1.0], velocities=[80], durations=[0.8], length=4.0)
VARIANTS = [
	SOURCE.accent(1.0, amount=25),
	SOURCE.accent(2.0, amount=-24),
	SOURCE.with_velocity(88),
	SOURCE.with_velocity((58, 108)),
]


@composition.pattern(channel=MOTIF_CHANNEL, beats=4)
def dynamic_line (p: subsequence.PatternBuilder) -> None:

	"""Cycle accented, softened, flat, and ranged velocity variants."""

	p.motif(VARIANTS[p.cycle % len(VARIANTS)], root=60, fit=0.0)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain gentle harmony framing the dynamic contrasts."""

	p.chord(chord, root=48, count=3, velocity=(46, 58), legato=0.92)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(78, 90))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
