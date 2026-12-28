"""Didactic example 05 - su.warp_stack commutative knob stacking.

Focuses exclusively on ``subsequence.sequence_utils.warp_stack()`` and both of
its parameters:

- ``value``: A probability/density float in ``[0, 1]`` or a per-step list of
  floats in ``[0, 1]``.
- ``amounts``: A sequence of warp knobs (each a scalar float or a per-step
  list) folded over ``value`` via ``density_warp()``.

Because ``density_warp()`` adds log-odds, stacking order does not matter:
``[0.25, 0.75]`` and ``[0.75, 0.25]`` are commutative and cancel back to
``value``. ``[0.5]`` is neutral and ``[]`` returns ``value`` unchanged.

Renders 16 bars to ``05_su_warp_stack.mid``.
"""

import pathlib
import random

import subsequence

su = subsequence.sequence_utils

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

STACK_CHANNEL = 1
ENVELOPE_CHANNEL = 10

SEED = 606
BASE_SCALAR = 0.5
BASE_LIST = [0.2, 0.4, 0.6, 0.8] * 4
ENVELOPE = [0.35, 0.5, 0.65, 0.8] * 4

# Verify commutativity, inverse cancellation, neutral knob, and empty stack.
forward_scalar = su.warp_stack(BASE_SCALAR, [0.25, 0.75])
reverse_scalar = su.warp_stack(BASE_SCALAR, [0.75, 0.25])
assert abs(forward_scalar - BASE_SCALAR) < 1e-12
assert abs(reverse_scalar - BASE_SCALAR) < 1e-12
assert abs(forward_scalar - reverse_scalar) < 1e-12
assert su.warp_stack(BASE_SCALAR, [0.5]) == BASE_SCALAR
assert su.warp_stack(BASE_SCALAR, []) == BASE_SCALAR

forward_list = su.warp_stack(BASE_LIST, [0.25, 0.75])
reverse_list = su.warp_stack(BASE_LIST, [0.75, 0.25])
assert all(abs(a - b) < 1e-12 for a, b in zip(forward_list, BASE_LIST))
assert all(abs(a - b) < 1e-12 for a, b in zip(reverse_list, BASE_LIST))
assert all(abs(a - b) < 1e-12 for a, b in zip(forward_list, reverse_list))
assert su.warp_stack(BASE_LIST, [0.5]) == BASE_LIST
assert su.warp_stack(BASE_LIST, []) == BASE_LIST

stacked_with_envelope = su.warp_stack(BASE_LIST, [0.6, ENVELOPE])
print(f"scalar [0.25, 0.75] -> {forward_scalar:.4f}, [0.75, 0.25] -> {reverse_scalar:.4f}")
print(f"list   [0.6, env][:4] -> {[round(v, 4) for v in stacked_with_envelope[:4]]}")

composition = subsequence.Composition(bpm=122, key="E", scale="minor", seed=42)


@composition.pattern(channel=STACK_CHANNEL, beats=4)
def stacked_knobs_part (p: subsequence.PatternBuilder) -> None:

	"""Cycle [0.25, 0.75], [0.75, 0.25], [0.5], and [] - all identical to BASE_LIST."""

	stacks = [[0.25, 0.75], [0.75, 0.25], [0.5], []]
	profile = su.warp_stack(BASE_LIST, stacks[p.cycle % len(stacks)])
	steps = su.density_to_steps(profile, random.Random(SEED))

	if steps:
		p.sequence(steps=steps, pitches=64, velocities=82)


@composition.pattern(channel=ENVELOPE_CHANNEL, beats=4)
def scalar_plus_envelope_part (p: subsequence.PatternBuilder) -> None:

	"""Stack a scalar knob (0.6) with a per-step envelope list."""

	profile = su.warp_stack(BASE_LIST, [0.6, ENVELOPE])
	steps = su.density_to_steps(profile, random.Random(SEED + p.cycle))

	if steps:
		p.sequence(steps=steps, pitches=42, velocities=74)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
