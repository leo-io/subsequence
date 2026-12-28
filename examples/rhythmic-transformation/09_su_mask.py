"""Didactic example 09 - su.mask selective retention by parallel mask or steps.

Focuses exclusively on ``subsequence.sequence_utils.mask()``:

- ``sequence``: Per-step data list to filter (here a 16-step velocity list).
- ``against``: Shorter or equal binary/truthy selector cycling across
  ``sequence``. Mutually exclusive with ``steps``.
- ``steps``: Explicit collection of active step indices (out-of-range indices
  are ignored). Mutually exclusive with ``against``.
- ``zero``: Value written to inactive steps (default ``0``; compared with
  custom ghost level ``25``).

Renders 16 bars to ``09_su_mask.mid``.
"""

import pathlib

import subsequence
from subsequence import sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

DRUM_CHANNEL = 10
DRUM_MAP = {"kick": 36, "closed_hat": 42}
BASE_VELOCITIES = [96, 80, 88, 76] * 4
AGAINST_MASK = [1, 0, 0, 1]
EXPLICIT_STEPS = [0, 3, 4, 7, 8, 11, 12, 15]

composition = subsequence.Composition(bpm=118, key="C", scale="minor", seed=42)


def _verify_contracts () -> None:

	"""Assert against/steps equivalence, zero replacement, and edge cases."""

	by_against = su.mask(BASE_VELOCITIES, against=AGAINST_MASK)
	by_steps = su.mask(BASE_VELOCITIES, steps=EXPLICIT_STEPS)
	assert by_against == by_steps

	ghosted = su.mask(BASE_VELOCITIES, against=AGAINST_MASK, zero=25)
	assert ghosted[1] == 25 and ghosted[2] == 25
	assert ghosted[0] == BASE_VELOCITIES[0] and ghosted[3] == BASE_VELOCITIES[3]

	# Out-of-range indices are ignored; empty against suppresses everything.
	assert su.mask(BASE_VELOCITIES, steps=[0, 99, -3]) == su.mask(BASE_VELOCITIES, steps=[0])
	assert su.mask(BASE_VELOCITIES, against=[]) == [0] * 16


_verify_contracts()


@composition.pattern(channel=DRUM_CHANNEL, beats=4, drum_note_map=DRUM_MAP)
def mask_showcase (p: subsequence.PatternBuilder) -> None:

	"""Compare unmasked, against= (zero=0), steps= (zero=0), and zero=25."""

	phase = p.cycle % 4
	if phase == 0:
		vels = BASE_VELOCITIES
	elif phase == 1:
		vels = su.mask(BASE_VELOCITIES, against=AGAINST_MASK)
	elif phase == 2:
		vels = su.mask(BASE_VELOCITIES, steps=EXPLICIT_STEPS)
	else:
		vels = su.mask(BASE_VELOCITIES, against=AGAINST_MASK, zero=25)

	p.hit_steps("kick", [0, 4, 8, 12], velocity=86, duration=0.25, grid=16)
	for step, vel in enumerate(vels):
		if vel > 0:
			p.hit_steps("closed_hat", [step], velocity=vel, duration=0.125, grid=16)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
