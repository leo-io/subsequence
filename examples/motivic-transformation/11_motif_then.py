"""Didactic example 11 - Motif.then, Motif.join, repetition, and Motif.stack.

Demonstrates sequential composition (``then()``, ``+``, ``Motif.join()``),
repetition (``*``), and parallel stacking (``stack()``) over warm
G-major harmony and bass.

Renders 16 bars to ``11_motif_then.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

MOTIF_CHANNEL = 1
CHORD_CHANNEL = 2
BASS_CHANNEL = 3

composition = subsequence.Composition(bpm=120, key="G", scale="major", seed=42)
composition.harmony(style="functional_major", cycle_beats=4, key_pull=0.25)

MOTIF_A = subsequence.Motif.degrees([1, 3], beats=[0.0, 1.0], velocities=[92, 80], durations=[0.8, 0.8], length=2.0)
MOTIF_B = subsequence.Motif.degrees([5, 4, 3, 2], beats=[0.0, 1.0, 2.0, 3.0], velocities=[86, 76, 82, 72], durations=[0.8, 0.8, 0.8, 0.8], length=4.0)

# then() returns one motif. The + operator preserves phrase segments.
STACKED = MOTIF_A.stack(MOTIF_B)
JOINED = subsequence.Motif.join([MOTIF_A, MOTIF_B, MOTIF_A])
REPEATED = MOTIF_A * 2
LINE = STACKED.then(JOINED) + REPEATED


@composition.pattern(channel=MOTIF_CHANNEL, beats=4)
def combined_line (p: subsequence.PatternBuilder) -> None:

	"""Walk the four-bar phrase one bar at a time."""

	p.phrase(LINE, root=67, fit=0.0)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain warm G-major harmony beneath the combined motifs."""

	p.chord(chord, root=55, count=3, velocity=(48, 60), legato=0.92)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
