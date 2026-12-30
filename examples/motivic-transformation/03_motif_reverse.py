"""Didactic example 03 - Motif.reverse and Motif.rotate.

Demonstrates retrograde mirroring (``reverse()``, which also flips control
ramp direction) and cyclic displacement (``rotate(beats)``) over a G-minor
harmony and bass anchor.

Renders 16 bars to ``03_motif_reverse.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

MOTIF_CHANNEL = 1
CHORD_CHANNEL = 2
BASS_CHANNEL = 3

composition = subsequence.Composition(bpm=118, key="G", scale="minor", seed=42)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.25)

SOURCE = (
	subsequence.Motif.generate(
		rhythm=[0.0, 0.5, 1.25, 2.5, 3.0],
		length=4.0,
		scale="minor",
		contour="ascending",
		velocities=[94, 74, 86, 90, 80],
		durations=[0.3, 0.6, 1.0, 0.35, 0.75],
		seed=42,
	)
	& subsequence.Motif.cc_ramp(control=74, start=24, end=116, beat_start=0.0, beat_end=4.0, shape="ease_in", length=4.0)
)
VARIANTS = [SOURCE, SOURCE.reverse(), SOURCE.rotate(1.0), SOURCE.rotate(-0.5)]


@composition.pattern(channel=MOTIF_CHANNEL, beats=4)
def motivic_line (p):

	"""Cycle source, reverse(), rotate(1.0), and rotate(-0.5)."""

	p.motif(VARIANTS[p.cycle % 4], root=55, fit=0.0)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p, chord):

	"""Sustain warm G-minor chords behind the retrograde and rotations."""

	p.chord(chord, root=48, count=3, velocity=(48, 60), legato=0.92)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p, chord):

	"""Anchor each bar with chord.bass_note()."""

	p.euclidean(chord.bass_note(48, octave_offset=-1), pulses=3, velocity=(80, 92), duration=0.45)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
