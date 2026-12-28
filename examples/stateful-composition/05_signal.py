"""Didactic example 05 - p.signal conductor sampling at pattern rebuild bar.

Focuses exclusively on ``PatternBuilder.signal(name)``:

- ``p.signal(name: str) -> float``: Shorthand for
  ``p.c.get(name, p.bar * p.bar_beats)``. Samples the named conductor line
  once at the start of the pattern's rebuild bar (it does not interpolate
  intra-bar; use ``p.c.get(name, p.start_beat + beat)`` for sub-bar values).

Defines a single conductor ramp ``"drive"`` from ``0.0`` to ``1.0`` over
``16.0`` beats (4 bars in 4/4) and samples it from both a 1-bar pattern and a
2-bar pattern, comparing their values at the shared bar positions ``bar=0``
and ``bar=2``.

Renders 16 bars to ``05_signal.mid``.
"""

import pathlib
import typing

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

ONE_BAR_CHANNEL = 1
TWO_BAR_CHANNEL = 2

one_bar_samples: typing.Dict[int, float] = {}
two_bar_samples: typing.Dict[int, float] = {}

composition = subsequence.Composition(bpm=120, key="E", scale="minor", seed=42)
composition.conductor.line("drive", 0.0, 1.0, duration_beats=16.0)


@composition.pattern(channel=ONE_BAR_CHANNEL, bars=1)
def one_bar_part (p: subsequence.PatternBuilder) -> None:

	"""Sample drive signal once per bar."""

	drive = p.signal("drive")
	one_bar_samples[p.bar] = drive
	velocity = int(55 + drive * 60)
	for i in range(4):
		p.note(64 + (i % 3) * 3, beat=i * 1.0, duration=0.45, velocity=velocity)


@composition.pattern(channel=TWO_BAR_CHANNEL, bars=2)
def two_bar_part (p: subsequence.PatternBuilder) -> None:

	"""Sample drive signal once every two bars."""

	drive = p.signal("drive")
	two_bar_samples[p.bar] = drive
	velocity = int(60 + drive * 55)
	p.note(40, beat=0.0, duration=7.5, velocity=velocity)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)

	# Both patterns sample the exact same value at shared bar positions 0 and 2.
	for shared_bar in (0, 2):
		assert shared_bar in one_bar_samples and shared_bar in two_bar_samples
		assert abs(one_bar_samples[shared_bar] - two_bar_samples[shared_bar]) < 1e-6

	assert one_bar_samples[0] == 0.0
	assert abs(one_bar_samples[2] - 0.5) < 1e-6

	print("one_bar samples (bars 0..4):", {b: round(one_bar_samples[b], 3) for b in range(5)})
	print("two_bar samples (bars 0,2,4):", {b: round(two_bar_samples[b], 3) for b in (0, 2, 4)})
