"""Didactic example 02 - p.velocity_shape (van der Corput distribution).

Demonstrates ``PatternBuilder.velocity_shape(low, high)``, which maps the
deterministic base-2 van der Corput low-discrepancy sequence onto ``[low, high]``
so dynamic variation spreads evenly across steps instead of clumping randomly:

- ``low``: Minimum MIDI velocity (default ``64``).
- ``high``: Maximum MIDI velocity (default ``127``).

Note: ``velocity_shape()`` must be called **after** notes are placed in the
pattern because it overwrites the velocity of every currently placed note.
It is completely deterministic and takes no ``seed`` or ``rng``.

Renders 16 bars to ``02_p_velocity_shape.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CH_WIDE_HIGH = 1
CH_SOFT_LOW = 2

STEPS = list(range(16))
PITCHES = [60, 62, 64, 67] * 4

wide_runs: list[list[int]] = []
soft_runs: list[list[int]] = []

composition = subsequence.Composition(bpm=114, key="C", scale="major", seed=42)


def _extract_velocities (p: subsequence.PatternBuilder) -> list[int]:

	"""Return velocities from ``p`` ordered by step pulse."""

	velocities: list[int] = []

	for pulse in sorted(p._pattern.steps.keys()):
		for note in p._pattern.steps[pulse].notes:
			velocities.append(note.velocity)

	return velocities


@composition.pattern(channel=CH_WIDE_HIGH, beats=4)
def shaped_default_range (p: subsequence.PatternBuilder) -> None:

	"""Populate 16 steps and apply ``p.velocity_shape(64, 127)``."""

	p.sequence(steps=STEPS, pitches=PITCHES, durations=0.18, velocities=100)
	p.velocity_shape(64, 127)

	velocities = _extract_velocities(p)
	assert len(velocities) == 16
	assert all(64 <= v <= 127 for v in velocities), f"Out of [64, 127]: {velocities}"

	if p.cycle < 2:
		wide_runs.append(velocities)


@composition.pattern(channel=CH_SOFT_LOW, beats=4)
def shaped_soft_range (p: subsequence.PatternBuilder) -> None:

	"""Populate 16 steps and apply ``p.velocity_shape(30, 96)``."""

	p.sequence(steps=STEPS, pitches=PITCHES, durations=0.18, velocities=100)
	p.velocity_shape(30, 96)

	velocities = _extract_velocities(p)
	assert len(velocities) == 16
	assert all(30 <= v <= 96 for v in velocities), f"Out of [30, 96]: {velocities}"

	if p.cycle < 2:
		soft_runs.append(velocities)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)

	assert wide_runs[0] == wide_runs[1], "velocity_shape(64, 127) must be deterministic"
	assert soft_runs[0] == soft_runs[1], "velocity_shape(30, 96) must be deterministic"
	assert wide_runs[0] != soft_runs[0], "Different bounds should shift velocity values"
