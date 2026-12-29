"""Didactic example 03 - p.bend indexed note pitch-bend gestures.

Demonstrates ``PatternBuilder.bend(note, amount, start, end, shape,
resolution)`` on a four-note phrase over gentle C-major harmony and bass,
contrasting target index, sign, timing window, easing curve, and resolution.

Renders 16 bars to ``03_p_bend.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

PHRASE_STEPS = [0, 4, 8, 12]
PHRASE_PITCHES = [60, 62, 64, 65]

composition = subsequence.Composition(bpm=100, key="C", scale="major", seed=42)
composition.harmony(progression=["Cmaj7", "Am7", "Fmaj7", "G7"], cycle_beats=4)


@composition.pattern(channel=1, beats=4)
def bend_showcase (p: subsequence.PatternBuilder) -> None:

	"""Cycle target index, sign, window, easing shape, and resolution."""

	p.sequence(steps=PHRASE_STEPS, pitches=PHRASE_PITCHES, velocity=(78, 94), durations=0.88)

	phase = p.cycle % 8
	if phase == 0:
		p.bend(note=0, amount=0.5, start=0.0, end=1.0, shape="linear", resolution=1)
	elif phase == 1:
		p.bend(note=-1, amount=0.5, start=0.0, end=1.0, shape="linear", resolution=1)
	elif phase == 2:
		p.bend(note=1, amount=0.5, start=0.0, end=1.0, shape="linear", resolution=1)
	elif phase == 3:
		p.bend(note=1, amount=-0.5, start=0.0, end=1.0, shape="linear", resolution=1)
	elif phase == 4:
		p.bend(note=2, amount=0.5, start=0.0, end=1.0, shape="linear", resolution=1)
	elif phase == 5:
		p.bend(note=2, amount=0.5, start=0.4, end=0.95, shape="linear", resolution=1)
	elif phase == 6:
		p.bend(note=2, amount=0.5, start=0.0, end=1.0, shape="ease_in_out", resolution=1)
	else:
		p.bend(note=2, amount=0.5, start=0.0, end=1.0, shape="linear", resolution=4)


@composition.pattern(channel=2, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain quiet unbent harmony framing the pitch-bend gestures."""

	p.chord(chord, root=48, count=3, velocity=(46, 58), legato=0.92)


@composition.pattern(channel=3, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(78, 90))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
