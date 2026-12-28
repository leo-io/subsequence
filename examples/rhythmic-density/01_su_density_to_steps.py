"""Didactic example 01 - su.density_to_steps probabilistic step firing.

Focuses exclusively on ``subsequence.sequence_utils.density_to_steps()`` and
every one of its parameters:

- ``density``: A scalar float in ``[0, 1]`` applied uniformly across the grid,
  or a per-step list of floats in ``[0, 1]``. Values at or below ``0.0`` never
  fire; values at or above ``1.0`` always fire.
- ``rng``: A seeded ``random.Random`` instance rolled independently for each
  step. Re-seeding a fresh ``random.Random(seed)`` reproduces the exact same
  fired step indices.
- ``length``: Required grid size when ``density`` is a scalar; ignored when
  ``density`` is a list (the list's own length determines the grid).

Returns **fired 0-based step indices** in ascending order - ready for
``p.sequence(steps=...)`` or ``p.hit_steps`` - rather than a binary 0/1 mask.

Renders 16 bars to ``01_su_density_to_steps.mid``.
"""

import pathlib
import random

import subsequence

su = subsequence.sequence_utils

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

HAT_CHANNEL = 10
RIM_CHANNEL = 1

SEED_SCALAR = 101
SEED_PROFILE = 202
GRID_LENGTH = 16
PROFILE = [1.0, 0.25, 0.5, 0.0] * 4

# Verify boundary cases and determinism at module load.
zero_steps = su.density_to_steps(0.0, random.Random(SEED_SCALAR), length=GRID_LENGTH)
full_steps = su.density_to_steps(1.0, random.Random(SEED_SCALAR), length=GRID_LENGTH)
half_steps_a = su.density_to_steps(0.5, random.Random(SEED_SCALAR), length=GRID_LENGTH)
half_steps_b = su.density_to_steps(0.5, random.Random(SEED_SCALAR), length=GRID_LENGTH)
profile_steps = su.density_to_steps(PROFILE, random.Random(SEED_PROFILE))

assert zero_steps == []
assert full_steps == list(range(GRID_LENGTH))
assert half_steps_a == half_steps_b
assert all(0 <= step < GRID_LENGTH for step in profile_steps)
assert all(profile_steps[i] < profile_steps[i + 1] for i in range(len(profile_steps) - 1))
assert {0, 4, 8, 12}.issubset(set(profile_steps))
assert {3, 7, 11, 15}.isdisjoint(set(profile_steps))

print(f"density=0.0  -> {zero_steps}")
print(f"density=1.0  -> {full_steps}")
print(f"density=0.5  -> {half_steps_a} (replay matches: {half_steps_a == half_steps_b})")
print(f"profile      -> {profile_steps}")

composition = subsequence.Composition(bpm=118, key="C", scale="minor", seed=42)
scalar_rng = random.Random(SEED_SCALAR)
profile_rng = random.Random(SEED_PROFILE)


@composition.pattern(channel=HAT_CHANNEL, beats=4)
def scalar_density_part (p: subsequence.PatternBuilder) -> None:

	"""Cycle through scalar densities 0.0, 0.5, 1.0, and deterministic 0.5 replay."""

	phase = p.cycle % 4

	if phase == 0:
		steps = su.density_to_steps(0.0, scalar_rng, length=GRID_LENGTH)
		assert steps == []
	elif phase == 1:
		steps = su.density_to_steps(0.5, scalar_rng, length=GRID_LENGTH)
	elif phase == 2:
		steps = su.density_to_steps(1.0, scalar_rng, length=GRID_LENGTH)
		assert steps == list(range(GRID_LENGTH))
	else:
		steps = su.density_to_steps(0.5, random.Random(SEED_SCALAR), length=GRID_LENGTH)
		assert steps == half_steps_a

	if steps:
		p.sequence(steps=steps, pitches=42, velocities=78)


@composition.pattern(channel=RIM_CHANNEL, beats=4)
def profile_density_part (p: subsequence.PatternBuilder) -> None:

	"""Roll the repeating 16-step probability profile into fired step indices."""

	steps = su.density_to_steps(PROFILE, profile_rng)
	assert {0, 4, 8, 12}.issubset(set(steps))
	assert {3, 7, 11, 15}.isdisjoint(set(steps))

	velocities = [68 + int(PROFILE[i] * 38) for i in steps]
	p.sequence(steps=steps, pitches=60, velocities=velocities)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
