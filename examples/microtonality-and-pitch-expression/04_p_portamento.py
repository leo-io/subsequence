"""Didactic example 04 - p.portamento continuous pitch glides.

Demonstrates ``PatternBuilder.portamento(time, shape, resolution, bend_range,
wrap)`` on narrow and wide monophonic lines over a quiet unbent bass drone.

Renders 16 bars to ``04_p_portamento.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

STEPS = [0, 4, 8, 12]
NARROW_PITCHES = [60, 62, 60, 61]
WIDE_PITCHES = [60, 67, 62, 72]

composition = subsequence.Composition(bpm=100, key="C", scale="chromatic", seed=42)


@composition.pattern(channel=1, beats=4)
def portamento_showcase (p: subsequence.PatternBuilder) -> None:

	"""Compare glide time, easing shape, wrap mode, and bend_range."""

	phase = p.cycle % 6
	if phase < 4:
		p.sequence(steps=STEPS, pitches=NARROW_PITCHES, velocity=(76, 92), durations=0.95)
		if phase == 0:
			p.portamento(time=0.1, shape="linear", resolution=1, bend_range=2.0, wrap=True)
		elif phase == 1:
			p.portamento(time=0.45, shape="linear", resolution=1, bend_range=2.0, wrap=True)
		elif phase == 2:
			p.portamento(time=0.45, shape="ease_in_out", resolution=1, bend_range=2.0, wrap=True)
		else:
			p.portamento(time=0.45, shape="ease_in_out", resolution=1, bend_range=2.0, wrap=False)
	elif phase == 4:
		p.sequence(steps=STEPS, pitches=WIDE_PITCHES, velocity=(76, 92), durations=0.95)
		p.portamento(time=0.35, shape="linear", resolution=1, bend_range=12.0, wrap=True)
	else:
		p.sequence(steps=STEPS, pitches=WIDE_PITCHES, velocity=(76, 92), durations=0.95)
		p.portamento(time=0.35, shape="linear", resolution=1, bend_range=None, wrap=True)


@composition.pattern(channel=2, beats=4)
def bass_pedal (p: subsequence.PatternBuilder) -> None:

	"""Hold a quiet unbent C3 reference tone beneath the glides."""

	p.note(48, beat=0.0, duration=3.5, velocity=(58, 70))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
