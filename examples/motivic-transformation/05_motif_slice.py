"""Didactic example 05 - Motif.slice fragmentation and window extraction.

Demonstrates ``Motif.slice(start, end)`` extracting half-open ``[start, end)``
windows from an E-minor motif and recombining the fragments over voice-led
harmony and bass.

Renders 16 bars to ``05_motif_slice.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

MOTIF_CHANNEL = 1
CHORD_CHANNEL = 2
BASS_CHANNEL = 3

composition = subsequence.Composition(bpm=114, key="E", scale="minor", seed=42)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.25)

SOURCE = subsequence.Motif.degrees(
	[1, 3, 5, 6, 5, 4, 2],
	beats=[0.0, 0.75, 1.5, 2.0, 2.5, 3.0, 3.5],
	velocities=[92, 76, 84, 98, 82, 74, 80],
	durations=[0.6, 0.5, 0.45, 0.45, 0.4, 0.4, 0.45],
	length=4.0,
)
FIRST_HALF = SOURCE.slice(0.0, 2.0)
SECOND_HALF = SOURCE.slice(2.0, 4.0)
VARIANTS = [SOURCE, FIRST_HALF + FIRST_HALF, SECOND_HALF + SECOND_HALF, SECOND_HALF + FIRST_HALF]


@composition.pattern(channel=MOTIF_CHANNEL, beats=4)
def fragmented_line (p: subsequence.PatternBuilder) -> None:

	"""Cycle full motif and recombined half-open slices."""

	p.phrase(VARIANTS[p.cycle % 4], root=64, fit=0.0)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain warm E-minor harmony underneath the fragmented line."""

	p.chord(chord, root=48, count=3, velocity=(48, 60), legato=0.92)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
