"""Didactic example 03 - p.scale_velocities step-dependent multipliers.

Demonstrates ``PatternBuilder.scale_velocities(factors, grid=None)`` applied
to identical constant-velocity hits (``velocity=100``) across 16 steps:

- ``factors``: Per-step velocity multipliers. Results clamp to MIDI ``[0, 127]``
  (``0.0`` silences a note). Steps with ``idx >= len(factors)`` are left
  unchanged with no wrap or cycling.
- ``grid``: Grid resolution used to map each note's original placed step onto
  ``factors`` (defaults to ``p.grid``). Passing ``grid=8`` maps the same beat
  positions onto an 8-step factor list.

Also verifies that ``scale_velocities()`` looks up each note's original placed
step even after ``swing()`` has shifted its playback pulse.

Renders 16 bars to ``03_p_scale_velocities.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CH_PARTIAL = 1
CH_FULL = 2
CH_GRID8 = 3

STEPS = list(range(16))
BASE_VELOCITY = 100
PARTIAL_FACTORS = [1.2, 0.5, 0.85, 0.5]
FULL_FACTORS = [
	1.25, 0.35, 1.0, 0.0,
	1.25, 0.35, 1.0, 0.5,
	1.25, 0.35, 1.0, 0.0,
	1.25, 0.35, 1.0, 0.7,
]
GRID8_FACTORS = [1.2, 0.4, 0.9, 0.5, 1.1, 0.3, 0.8, 0.0]

composition = subsequence.Composition(bpm=118, key="D", scale="minor", seed=42)


def _extract_velocities (p: subsequence.PatternBuilder) -> list[int]:

	"""Return velocities from ``p`` ordered by step pulse."""

	velocities: list[int] = []

	for pulse in sorted(p._pattern.steps.keys()):
		for note in p._pattern.steps[pulse].notes:
			velocities.append(note.velocity)

	return velocities


@composition.pattern(channel=CH_PARTIAL, beats=4)
def partial_factors (p: subsequence.PatternBuilder) -> None:

	"""Apply a 4-element factor list; steps >= 4 stay untouched at 100."""

	p.sequence(steps=STEPS, pitches=60, durations=0.16, velocities=BASE_VELOCITY)
	p.swing(percent=58.0, grid=0.25)
	p.scale_velocities(PARTIAL_FACTORS, grid=16)

	velocities = _extract_velocities(p)
	assert len(velocities) == 16
	assert velocities[:4] == [120, 50, 85, 50], f"Unexpected partial start: {velocities[:4]}"
	assert all(v == BASE_VELOCITY for v in velocities[4:]), (
		f"Steps >= len(factors) should stay {BASE_VELOCITY}: {velocities[4:]}"
	)


@composition.pattern(channel=CH_FULL, beats=4)
def full_factors (p: subsequence.PatternBuilder) -> None:

	"""Apply a full 16-step factor list with accent, attenuation, zero and unity."""

	p.sequence(steps=STEPS, pitches=64, durations=0.16, velocities=BASE_VELOCITY)
	p.scale_velocities(FULL_FACTORS, grid=16)

	velocities = _extract_velocities(p)
	expected = [max(0, min(127, int(BASE_VELOCITY * f))) for f in FULL_FACTORS]
	assert velocities == expected, f"Expected {expected}, got {velocities}"
	assert velocities[3] == 0 and velocities[11] == 0, "0.0 factor must silence the note"


@composition.pattern(channel=CH_GRID8, beats=4)
def alternate_grid8 (p: subsequence.PatternBuilder) -> None:

	"""Map the same 16 hits onto an 8-step factor list via ``grid=8``."""

	p.sequence(steps=[0, 2, 4, 6, 8, 10, 12, 14], pitches=67, durations=0.25, velocities=BASE_VELOCITY)
	p.scale_velocities(GRID8_FACTORS, grid=8)

	velocities = _extract_velocities(p)
	expected = [max(0, min(127, int(BASE_VELOCITY * f))) for f in GRID8_FACTORS]
	assert velocities == expected, f"Expected {expected}, got {velocities}"


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
