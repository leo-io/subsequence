"""Didactic example 05 - p.build_velocity_ramp easing curves.

Demonstrates ``PatternBuilder.build_velocity_ramp(low, high, shape, grid)``
across all 7 built-in easing curves (``linear``, ``ease_in``, ``ease_out``,
``ease_in_out``, ``exponential``, ``logarithmic``, ``s_curve``) at both
``grid=8`` and ``grid=16``, for crescendo (``32 -> 120``) and diminuendo
(``120 -> 32``):

- ``low``: Starting MIDI velocity (clamped to ``0..127``).
- ``high``: Ending MIDI velocity (clamped to ``0..127``).
- ``shape``: Easing curve name controlling concavity between endpoints.
- ``grid``: Number of steps returned (defaults to ``p.grid``).

Renders 16 bars to ``05_p_build_velocity_ramp.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CH_CRESCENDO = 1
CH_DIMINUENDO = 2

SHAPES = [
	"linear",
	"ease_in",
	"ease_out",
	"ease_in_out",
	"exponential",
	"logarithmic",
	"s_curve",
]

composition = subsequence.Composition(bpm=120, key="C", scale="major", seed=42)
ramp_summary: dict[str, tuple[int, int, int]] = {}


@composition.pattern(channel=CH_CRESCENDO, beats=4)
def crescendo_ramps (p: subsequence.PatternBuilder) -> None:

	"""Sweep through all 7 easing curves as a 16-step crescendo (32 -> 120)."""

	shape = SHAPES[p.cycle % len(SHAPES)]
	ramp_16 = p.build_velocity_ramp(32, 120, shape=shape, grid=16)
	ramp_8 = p.build_velocity_ramp(32, 120, shape=shape, grid=8)

	assert len(ramp_16) == 16
	assert len(ramp_8) == 8
	assert all(0 <= v <= 127 for v in ramp_16)
	assert all(0 <= v <= 127 for v in ramp_8)

	ramp_summary[shape] = (ramp_16[0], ramp_16[len(ramp_16) // 2], ramp_16[-1])

	p.sequence(steps=list(range(16)), pitches=60, durations=0.18, velocities=ramp_16)


@composition.pattern(channel=CH_DIMINUENDO, beats=4)
def diminuendo_ramps (p: subsequence.PatternBuilder) -> None:

	"""Sweep through all 7 easing curves as a 16-step diminuendo (120 -> 32)."""

	shape = SHAPES[p.cycle % len(SHAPES)]
	ramp_16 = p.build_velocity_ramp(120, 32, shape=shape, grid=16)

	assert len(ramp_16) == 16
	assert all(0 <= v <= 127 for v in ramp_16)
	assert ramp_16[0] >= ramp_16[-1]

	p.sequence(steps=list(range(16)), pitches=67, durations=0.18, velocities=ramp_16)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)

	# Verify concavity contrast: ease_in lingers low, ease_out rises early.
	assert ramp_summary["ease_in"][1] < ramp_summary["linear"][1]
	assert ramp_summary["ease_out"][1] > ramp_summary["linear"][1]
