"""Didactic example 03 - p.bend indexed note pitch-bend gestures.

Focuses on ``PatternBuilder.bend()`` and every parameter on a fixed 4-note
phrase:

- ``note``: 0-based or negative index of the target note (``0`` = first,
  ``-1`` = last).
- ``amount``: Target bend normalised to ``-1.0..1.0`` (positive = up,
  negative = down; at ±2 st range, ``0.5`` = +1 semitone).
- ``start`` and ``end``: Fractions of the target note's duration
  (``0.0..1.0``) defining when the ramp begins and ends.
- ``shape``: Easing curve name (e.g. ``"linear"`` vs ``"ease_in_out"``).
- ``resolution``: Control steps between pitch-bend messages (``1`` = dense,
  ``4`` = stepped).

``p.bend()`` automatically resets the pitch wheel to ``0.0`` at the next note's
onset and is laid when the build finishes against the final note positions.

Renders 16 bars to ``03_p_bend.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

PHRASE_STEPS = [0, 4, 8, 12]
PHRASE_PITCHES = [60, 62, 64, 65]

composition = subsequence.Composition(bpm=100, key="C", scale="major", seed=42)


@composition.pattern(channel=1, beats=4)
def bend_showcase (p: subsequence.PatternBuilder) -> None:

	"""Isolate note index, bend sign, start/end window, shape, and resolution."""

	p.sequence(steps=PHRASE_STEPS, pitches=PHRASE_PITCHES, velocity=88, durations=0.9)

	phase = p.cycle % 8
	if phase == 0:
		# (1a) First note bent up full duration, linear, dense.
		p.bend(note=0, amount=0.5, start=0.0, end=1.0, shape="linear", resolution=1)
	elif phase == 1:
		# (1b) Last note bent up full duration, linear, dense.
		p.bend(note=-1, amount=0.5, start=0.0, end=1.0, shape="linear", resolution=1)
	elif phase == 2:
		# (2a) Positive bend (+0.5) on note 1.
		p.bend(note=1, amount=0.5, start=0.0, end=1.0, shape="linear", resolution=1)
	elif phase == 3:
		# (2b) Negative bend (-0.5) on note 1.
		p.bend(note=1, amount=-0.5, start=0.0, end=1.0, shape="linear", resolution=1)
	elif phase == 4:
		# (3a) Full duration bend (start=0.0, end=1.0).
		p.bend(note=2, amount=0.5, start=0.0, end=1.0, shape="linear", resolution=1)
	elif phase == 5:
		# (3b) Delayed bend (start=0.4, end=0.95).
		p.bend(note=2, amount=0.5, start=0.4, end=0.95, shape="linear", resolution=1)
	elif phase == 6:
		# (4) Easing curve comparison: ease_in_out vs linear (above).
		p.bend(note=2, amount=0.5, start=0.0, end=1.0, shape="ease_in_out", resolution=1)
	else:
		# (5) Resolution comparison: stepped (resolution=4) vs dense (resolution=1).
		p.bend(note=2, amount=0.5, start=0.0, end=1.0, shape="linear", resolution=4)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
