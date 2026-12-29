"""Didactic example 05 - p.slide selective TB-303-style pitch slides.

Demonstrates ``PatternBuilder.slide()`` targeting slide notes by either
``notes=[1, 3]`` or ``steps=[4, 12]`` and toggling ``extend`` and ``wrap``,
paired with a soft upper chord bed.

Renders 16 bars to ``05_p_slide.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

BASS_STEPS = [0, 4, 8, 12]
BASS_PITCHES = [36, 38, 36, 37]

composition = subsequence.Composition(bpm=124, key="C", scale="chromatic", seed=42)
composition.harmony(style="suspended", cycle_beats=4)


@composition.pattern(channel=1, beats=4)
def slide_bassline (p: subsequence.PatternBuilder) -> None:

	"""Compare notes vs steps selection while toggling extend and wrap."""

	p.sequence(steps=BASS_STEPS, pitches=BASS_PITCHES, velocity=(88, 102), durations=0.55)

	phase = p.cycle % 4
	if phase == 0:
		p.slide(notes=[1, 3], time=0.2, shape="linear", resolution=1, bend_range=2.0, wrap=True, extend=True)
	elif phase == 1:
		p.slide(steps=[4, 12], time=0.2, shape="linear", resolution=1, bend_range=2.0, wrap=True, extend=True)
	elif phase == 2:
		p.slide(notes=[1, 3], time=0.2, shape="linear", resolution=1, bend_range=2.0, wrap=True, extend=False)
	else:
		p.slide(steps=[4, 12], time=0.2, shape="linear", resolution=1, bend_range=2.0, wrap=False, extend=True)


@composition.pattern(channel=2, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain gentle suspended harmony above the sliding bassline."""

	p.chord(chord, root=60, count=3, velocity=(44, 56), legato=0.92)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
