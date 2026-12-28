"""Didactic example 03 - su.logistic_map nonlinear and chaotic evolution.

Focuses exclusively on ``subsequence.sequence_utils.logistic_map()`` and its
three parameters:

- ``r``: Growth rate controlling bifurcation regime (``< 3.0`` fixed point,
  ``3.0..3.57`` period-doubling, ``> 3.57`` chaos).
- ``steps``: Number of iterations to generate.
- ``x0``: Initial value in ``(0.0, 1.0)`` (default ``0.5``).

Strictly deterministic (no ``rng``). Four 4-bar phases (16 bars total) map
outputs in ``[0.0, 1.0]`` directly to MIDI velocities ``40..120``:

- Bars 1-4: ``r = 2.8, x0 = 0.5`` (fixed-point convergence).
- Bars 5-8: ``r = 3.2, x0 = 0.5`` (period-2 oscillation).
- Bars 9-12: ``r = 3.9, x0 = 0.5`` (chaos).
- Bars 13-16: ``r = 3.9, x0 = 0.5001`` (perturbed initial value proving
  sensitive dependence / divergence from bars 9-12).

Renders 16 bars to ``03_su_logistic_map.mid``.
"""

import pathlib
import typing

import subsequence
import subsequence.sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
STEPS = 16
PITCHES = [60, 62, 63, 65, 67, 70, 72, 74]

fixed_seq = su.logistic_map(r=2.8, steps=STEPS, x0=0.5)
period2_seq = su.logistic_map(r=3.2, steps=STEPS, x0=0.5)
chaos_a = su.logistic_map(r=3.9, steps=STEPS, x0=0.5)
chaos_b = su.logistic_map(r=3.9, steps=STEPS, x0=0.5001)

assert len(fixed_seq) == STEPS
assert len(period2_seq) == STEPS
assert len(chaos_a) == STEPS
assert len(chaos_b) == STEPS

for seq in (fixed_seq, period2_seq, chaos_a, chaos_b):
	assert all(0.0 <= v <= 1.0 for v in seq)

# Fixed point settles; period-2 alternates; perturbed chaotic runs diverge.
assert abs(fixed_seq[-1] - fixed_seq[-2]) < 1e-2
assert abs(period2_seq[-1] - period2_seq[-3]) < 1e-2
assert abs(period2_seq[-1] - period2_seq[-2]) > 0.1
assert chaos_a != chaos_b
# At x0=0.5 the derivative is zero, so divergence explodes after ~20-32 steps.
chaos_a_long = su.logistic_map(r=3.9, steps=32, x0=0.5)
chaos_b_long = su.logistic_map(r=3.9, steps=32, x0=0.5001)
assert max(abs(a - b) for a, b in zip(chaos_a_long, chaos_b_long)) > 0.5


def to_velocity (value: float) -> int:

	"""Map a normalised ``[0.0, 1.0]`` value to MIDI velocity ``40..120``."""

	return int(round(40 + value * 80))


def play_regime (p: subsequence.PatternBuilder, values: typing.List[float]) -> None:

	"""Place 16 sixteenth-note attacks whose velocities follow ``values``."""

	for i, val in enumerate(values):
		pitch = PITCHES[i % len(PITCHES)]
		p.note(pitch=pitch, beat=i * 0.25, velocity=to_velocity(val), duration=0.2)


composition = subsequence.Composition(bpm=120, key="C", scale="minor", seed=1)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def logistic_velocities (p: subsequence.PatternBuilder) -> None:

	"""Step through fixed-point, period-2, chaotic, and perturbed chaotic regimes."""

	phase = p.cycle // 4

	if phase == 0:
		play_regime(p, fixed_seq)
	elif phase == 1:
		play_regime(p, period2_seq)
	elif phase == 2:
		play_regime(p, chaos_a)
	else:
		play_regime(p, chaos_b)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
