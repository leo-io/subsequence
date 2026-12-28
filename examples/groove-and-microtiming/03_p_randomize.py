"""Didactic example 03 - p.randomize timing and velocity humanisation.

Focuses exclusively on ``PatternBuilder.randomize()`` and every one of its
parameters:

- ``timing``: Maximum random timing offset in beats (default ``0.03``). Notes
  shift by a uniform random amount in ``[-timing, +timing]`` beats, rounded to
  whole pulses of ``comp.ppqn`` (clamped to pulse 0 at the lower bound).
- ``velocity``: Normalised velocity scale fraction in ``0.0..1.0`` (default
  ``0.0`` - timing-only when called with no arguments). Each note's velocity is
  multiplied by a uniform draw in ``[1 - velocity, 1 + velocity]``, clamped to
  ``1..127``.
- ``seed``: Fixes the random variations for that call.
- ``rng``: Explicit ``random.Random`` stream (honours ``rng > seed > p.rng``).

Compares four 4-bar phases with the same placed pattern and fixed seed:
1. Unrandomised baseline (bars 1-4).
2. Timing-only: ``timing=0.04, velocity=0.0`` (bars 5-8).
3. Velocity-only: ``timing=0.0, velocity=0.35`` (bars 9-12).
4. Combined: ``timing=0.04, velocity=0.35`` (bars 13-16).

Renders 16 bars to ``03_p_randomize.mid``.
"""

import pathlib
import random

import subsequence
import subsequence.pattern

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

DRUM_CHANNEL = 10
PPQN = 960
BASE_VELOCITY = 80
FIXED_SEED = 1234

composition = subsequence.Composition(bpm=116, key="C", scale="major", ppqn=PPQN, seed=42)


def _build_phase (timing: float, velocity: float, seed: int = FIXED_SEED) -> subsequence.pattern.Pattern:

	"""Build a single 4-beat reference pattern with the given randomize settings."""

	pat = subsequence.pattern.Pattern(channel=DRUM_CHANNEL, length=4, pulses_per_beat=PPQN)
	pb = subsequence.PatternBuilder(pat, cycle=0)
	pb.hit_steps(42, range(16), velocity=BASE_VELOCITY)
	pb.randomize(timing=timing, velocity=velocity, seed=seed)
	return pat


def _check_randomize_contracts () -> None:

	"""Assert timing-only, velocity-only, combined, and rng > seed precedence."""

	baseline = _build_phase(timing=0.0, velocity=0.0)
	timing_only = _build_phase(timing=0.04, velocity=0.0)
	velocity_only = _build_phase(timing=0.0, velocity=0.35)
	combined = _build_phase(timing=0.04, velocity=0.35)

	def _events (pat: subsequence.pattern.Pattern) -> list[tuple[int, int]]:

		"""Return sorted (pulse, velocity) pairs for assertions."""

		return sorted((pulse, note.velocity) for pulse, step in pat.steps.items() for note in step.notes)

	base_ev = _events(baseline)
	time_ev = _events(timing_only)
	vel_ev = _events(velocity_only)
	comb_ev = _events(combined)

	# Baseline has fixed pulse grid and untouched velocity.
	assert all(vel == BASE_VELOCITY for _, vel in base_ev)

	# Timing-only shifts pulses and keeps velocities untouched.
	assert [p for p, _ in time_ev] != [p for p, _ in base_ev]
	assert all(vel == BASE_VELOCITY for _, vel in time_ev)

	# Velocity-only keeps exact grid pulses and spreads velocities.
	assert [p for p, _ in vel_ev] == [p for p, _ in base_ev]
	assert min(vel for _, vel in vel_ev) < BASE_VELOCITY < max(vel for _, vel in vel_ev)

	# Combined changes both axes.
	assert [p for p, _ in comb_ev] != [p for p, _ in base_ev]
	assert min(vel for _, vel in comb_ev) < max(vel for _, vel in comb_ev)

	# Precedence: rng overrides seed.
	pat_a = subsequence.pattern.Pattern(channel=DRUM_CHANNEL, length=4, pulses_per_beat=PPQN)
	pat_b = subsequence.pattern.Pattern(channel=DRUM_CHANNEL, length=4, pulses_per_beat=PPQN)
	for pat, rng_seed in ((pat_a, 999), (pat_b, 999)):
		pb = subsequence.PatternBuilder(pat, cycle=0)
		pb.hit_steps(42, range(16), velocity=BASE_VELOCITY)
		pb.randomize(timing=0.04, velocity=0.35, seed=FIXED_SEED, rng=random.Random(rng_seed))
	assert _events(pat_a) == _events(pat_b)


@composition.pattern(channel=DRUM_CHANNEL, beats=4)
def humanized_hats (p: subsequence.PatternBuilder) -> None:

	"""Cycle through four 4-bar phases comparing timing and velocity humanisation."""

	phase = (p.cycle // 4) % 4
	p.hit_steps(42, range(16), velocity=BASE_VELOCITY)

	if phase == 0:
		# Phase 0: unrandomised baseline.
		pass
	elif phase == 1:
		# Phase 1: timing-only.
		p.randomize(timing=0.04, velocity=0.0, seed=FIXED_SEED)
	elif phase == 2:
		# Phase 2: velocity-only.
		p.randomize(timing=0.0, velocity=0.35, seed=FIXED_SEED)
	else:
		# Phase 3: combined timing and velocity.
		p.randomize(timing=0.04, velocity=0.35, seed=FIXED_SEED)


if __name__ == "__main__":

	_check_randomize_contracts()
	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
