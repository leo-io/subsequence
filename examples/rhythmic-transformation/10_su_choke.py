"""Didactic example 10 - su.choke complement suppression (hi-hat vs kick).

Focuses exclusively on ``subsequence.sequence_utils.choke()``:

- ``sequence``: Per-step data list to suppress (16-step hi-hat velocities).
- ``against``: Parallel selector; steps are suppressed where truthy.
  Mutually exclusive with ``steps``.
- ``steps``: Explicit step indices to suppress. Mutually exclusive with
  ``against``.
- ``floor``: Value written to suppressed steps (default ``0`` complete choke;
  compared with residual ghost level ``28``).

Asserts exact complement equivalence:
``choke(seq, against=a) == mask(seq, against=[not x for x in a])``.

Renders 16 bars to ``10_su_choke.mid``.
"""

import pathlib

import subsequence
from subsequence import sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

DRUM_CHANNEL = 10
DRUM_MAP = {"kick": 36, "closed_hat": 42}
HAT_VELOCITIES = [84] * 16
KICK_STEPS = [0, 4, 8, 10, 12]
KICK_MASK = [1 if i in KICK_STEPS else 0 for i in range(16)]

composition = subsequence.Composition(bpm=122, key="C", scale="minor", seed=42)


def _verify_contracts () -> None:

	"""Assert against/steps equivalence, floor=28, and mask complement."""

	choked_against = su.choke(HAT_VELOCITIES, against=KICK_MASK)
	choked_steps = su.choke(HAT_VELOCITIES, steps=KICK_STEPS)
	assert choked_against == choked_steps

	complement = su.mask(HAT_VELOCITIES, against=[not x for x in KICK_MASK])
	assert choked_against == complement

	residual = su.choke(HAT_VELOCITIES, against=KICK_MASK, floor=28)
	for step in KICK_STEPS:
		assert residual[step] == 28
	assert residual[1] == HAT_VELOCITIES[1]


_verify_contracts()


@composition.pattern(channel=DRUM_CHANNEL, beats=4, drum_note_map=DRUM_MAP)
def choke_showcase (p: subsequence.PatternBuilder) -> None:

	"""Compare unchoked hats, floor=0 (against and steps), and floor=28."""

	phase = p.cycle % 4
	if phase == 0:
		vels = HAT_VELOCITIES
	elif phase == 1:
		vels = su.choke(HAT_VELOCITIES, against=KICK_MASK)
	elif phase == 2:
		vels = su.choke(HAT_VELOCITIES, steps=KICK_STEPS)
	else:
		vels = su.choke(HAT_VELOCITIES, against=KICK_MASK, floor=28)

	p.hit_steps("kick", KICK_STEPS, velocity=98, duration=0.25, grid=16)
	for step, vel in enumerate(vels):
		if vel > 0:
			p.hit_steps("closed_hat", [step], velocity=vel, duration=0.125, grid=16)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
