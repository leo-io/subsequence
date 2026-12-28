"""Didactic example 02 - comp.pattern lengths, steps, and polymeter.

Focuses on ``@composition.pattern(...)`` temporal sizing parameters:

- ``beats``: Pattern cycle duration directly in quarter-note beats.
- ``bars``: Pattern cycle duration in musical bars (multiplied by ``bar_beats``).
- ``steps``: Number of discrete steps in the pattern.
- ``step_duration``: Duration of each step in quarter-note beats.

Demonstrates three equivalent 4-beat cycles in 4/4 (``beats=4``, ``bars=1``,
and ``steps=16, step_duration=0.25``) alongside a polymetric 5-step pattern
(``steps=5, step_duration=0.25`` -> ``1.25`` beats). The LCM of 5 and 16 is
80 steps, so the polymetric pattern realigns with the 4/4 downbeat every
5 bars.

Renders 16 bars to ``02_comp_pattern.mid``.
"""

import math
import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

REF_BEATS_CHANNEL = 1
REF_BARS_CHANNEL = 2
REF_STEPS_CHANNEL = 3
POLY_CHANNEL = 4

composition = subsequence.Composition(bpm=120, time_signature=(4, 4), seed=42)

observed_lengths: dict[str, tuple[float, int, float]] = {}


@composition.pattern(channel=REF_BEATS_CHANNEL, beats=4)
def ref_beats (p: subsequence.PatternBuilder) -> None:

	"""Equivalent 4-beat cycle declared with beats=4."""

	observed_lengths["beats"] = (p.step_beats * p.grid, p.grid, p.step_beats)
	p.note(48, beat=0.0, duration=0.4, velocity=92)


@composition.pattern(channel=REF_BARS_CHANNEL, bars=1)
def ref_bars (p: subsequence.PatternBuilder) -> None:

	"""Equivalent 4-beat cycle declared with bars=1 in 4/4."""

	observed_lengths["bars"] = (p.step_beats * p.grid, p.grid, p.step_beats)
	p.note(55, beat=1.0, duration=0.25, velocity=74)
	p.note(55, beat=3.0, duration=0.25, velocity=74)


@composition.pattern(channel=REF_STEPS_CHANNEL, steps=16, step_duration=0.25)
def ref_steps (p: subsequence.PatternBuilder) -> None:

	"""Equivalent 4-beat cycle declared with steps=16, step_duration=0.25."""

	observed_lengths["steps"] = (p.step_beats * p.grid, p.grid, p.step_beats)
	for step in range(0, 16, 4):
		p.note(60, beat=step * p.step_beats, duration=0.2, velocity=70)


@composition.pattern(channel=POLY_CHANNEL, steps=5, step_duration=0.25)
def polymetric_five (p: subsequence.PatternBuilder) -> None:

	"""Polymetric 5-step cycle (1.25 beats) phasing against the 4-beat grid."""

	observed_lengths["poly"] = (p.step_beats * p.grid, p.grid, p.step_beats)
	p.note(72, beat=0.0, duration=0.18, velocity=98)
	p.note(67, beat=p.step_beats * 2, duration=0.15, velocity=72)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)

	assert observed_lengths["beats"] == (4.0, 16, 0.25)
	assert observed_lengths["bars"] == (4.0, 16, 0.25)
	assert observed_lengths["steps"] == (4.0, 16, 0.25)
	assert observed_lengths["poly"] == (1.25, 5, 0.25)
	assert math.lcm(5, 16) == 80
	assert math.lcm(5, 16) * 0.25 / composition.bar_beats == 5.0
