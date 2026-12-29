"""Didactic example 08 - Motif.pitched replacing pitch content on one rhythm.

Demonstrates ``Motif.pitched(spec)`` applying an absolute MIDI note, a
``Degree``, or a ``ChordTone`` string (``"third"``) onto a single rhythmic
timeline while preserving beats, durations, velocities, and probabilities.

Renders 16 bars to ``08_motif_pitched.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

MOTIF_CHANNEL = 1
CHORD_CHANNEL = 2
BASS_CHANNEL = 3

composition = subsequence.Composition(bpm=118, key="C", scale="major", seed=42)
composition.harmony(style="functional_major", cycle_beats=4, key_pull=0.3)

TIMELINE = subsequence.Motif.hits(
	"claves",
	beats=[0.0, 0.75, 1.5, 2.0, 3.0, 3.5],
	velocities=[98, 72, 86, 94, 76, 84],
	durations=[0.5, 0.35, 0.4, 0.6, 0.35, 0.4],
	probabilities=[1.0, 0.9, 1.0, 1.0, 0.85, 1.0],
	length=4.0,
)
AS_MIDI = TIMELINE.pitched(60)
AS_DEGREE = TIMELINE.pitched(subsequence.Degree(5))
AS_THIRD = TIMELINE.pitched("third")
VARIANTS = [AS_MIDI, AS_DEGREE, AS_THIRD]


@composition.pattern(channel=MOTIF_CHANNEL, beats=4)
def repitched_line (p: subsequence.PatternBuilder) -> None:

	"""Cycle absolute MIDI, Degree(5), and ChordTone('third') on one rhythm."""

	p.motif(VARIANTS[p.cycle % len(VARIANTS)], root=60, fit=0.0)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain warm harmony so repitched ChordTone colours stand out."""

	p.chord(chord, root=48, count=3, velocity=(48, 60), legato=0.92)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
