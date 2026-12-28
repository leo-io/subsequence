"""Didactic example 07 - p.lorenz deterministic strange-attractor trajectories.

Focuses exclusively on ``PatternBuilder.lorenz()`` over 16 bars. Unlike the
other algorithmic pitch generators, ``p.lorenz()`` takes **no** ``seed`` or
``rng`` parameter because it is strictly deterministic.

- ``pitches``: Pitch pool indexed by normalised ``x`` coordinate. Empty list
  raises ``ValueError``.
- ``spacing``: Beats between notes (default ``0.25``). Must be positive.
- ``velocity``: Fixed ``int`` or ``(low, high)`` range modulated by ``y``.
- ``duration``: Maximum gate length modulated by ``z``.
- ``dt``: Integration time step between consecutive notes (``0.001..0.5``).
- ``sigma``, ``rho``, ``beta``: Lorenz system parameters (defaults ``10.0``,
  ``28.0``, ``8/3``).
- ``x0``, ``y0``, ``z0``: Initial state coordinates. Sensitive dependence on
  initial conditions causes nearby values (``0.1`` vs ``0.100001``) to diverge
  across bars.
- ``mapping``: Optional callable ``(x, y, z) -> (pitch, velocity, duration)``
  or ``None`` for a rest, overriding default pitch, velocity and duration.

Phases (16 bars total):
1. Bars 1-4: continuous 4-bar run demonstrating automatic trajectory
   continuation via ``start=self.cycle * n_steps``.
2. Bars 5-8: parameter isolation comparing ``dt=0.02``, ``sigma=14.0``,
   ``rho=20.0`` (non-chaotic) and ``beta=4.0`` against the default attractor.
3. Bars 9-12: sensitive dependence comparing ``x0=0.1`` vs ``x0=0.100001``.
4. Bars 13-16: custom ``mapping(x, y, z) -> (pitch, velocity, duration)``.

Renders 16 bars to ``07_p_lorenz.mid``.
"""

import pathlib
import typing

import subsequence
import subsequence.pattern
import subsequence.pattern_builder

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
POOL = [60, 62, 63, 65, 67, 68, 70, 72]

composition = subsequence.Composition(bpm=112, key="C", scale="minor", seed=88)


def _bar (cycle: int = 0) -> typing.Tuple[subsequence.pattern.Pattern, subsequence.pattern_builder.PatternBuilder]:

	"""Return a detached 4-beat pattern and builder for off-line assertions."""

	pattern = subsequence.pattern.Pattern(channel=0, length=4, pulses_per_beat=24)
	builder = subsequence.pattern_builder.PatternBuilder(pattern=pattern, cycle=cycle, default_grid=16, data={})

	return pattern, builder


def _notes (pattern: subsequence.pattern.Pattern) -> typing.List[typing.Tuple[int, int]]:

	"""Return the placed notes as sorted ``(pulse, pitch)`` pairs."""

	return sorted((pulse, note.pitch) for pulse, step in pattern.steps.items() for note in step.notes)


def _custom_mapping (x: float, y: float, z: float) -> typing.Optional[typing.Tuple[typing.Union[int, str], int, float]]:

	"""Map normalised (x, y, z) coordinates to pitch, velocity and duration."""

	if z < 0.15:
		return None

	idx = min(int(x * len(POOL)), len(POOL) - 1)
	velocity = int(55 + y * 55)
	duration = 0.08 + z * 0.24

	return (POOL[idx], velocity, duration)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def lead (p: subsequence.PatternBuilder) -> None:

	"""Demonstrate continuation, parameter isolation, sensitivity and mapping."""

	if p.cycle < 4:
		# Phase 1: continuous 4-bar run with default chaotic parameters.
		p.lorenz(POOL, spacing=0.25, velocity=(60, 108), duration=0.22)

	elif p.cycle < 8:
		# Phase 2: isolate dt, sigma, rho (non-chaotic) and beta one at a time.
		slot = p.cycle - 4
		if slot == 0:
			p.lorenz(POOL, spacing=0.25, velocity=(60, 108), duration=0.22, dt=0.02)
		elif slot == 1:
			p.lorenz(POOL, spacing=0.25, velocity=(60, 108), duration=0.22, sigma=14.0)
		elif slot == 2:
			p.lorenz(POOL, spacing=0.25, velocity=(60, 108), duration=0.22, rho=20.0)
		else:
			p.lorenz(POOL, spacing=0.25, velocity=(60, 108), duration=0.22, beta=4.0)

	elif p.cycle < 12:
		# Phase 3: sensitive dependence on initial condition x0.
		x0 = 0.1 if p.cycle < 10 else 0.100001
		p.lorenz(POOL, spacing=0.25, velocity=(60, 108), duration=0.22, x0=x0)

	else:
		# Phase 4: custom mapping(x, y, z) overriding default pitch/velocity/duration.
		p.lorenz(POOL, spacing=0.25, mapping=_custom_mapping)


def _check_contracts () -> None:

	"""Assert the documented lorenz() invariants on detached bars."""

	# Empty pitches raises ValueError.
	try:
		_bar()[1].lorenz([])
		raise AssertionError("lorenz() accepted empty pitches")
	except ValueError:
		pass

	# Non-positive spacing raises ValueError.
	try:
		_bar()[1].lorenz(POOL, spacing=0.0)
		raise AssertionError("lorenz() accepted spacing=0.0")
	except ValueError:
		pass

	# Strictly deterministic for the same cycle and parameters.
	p_a, b_a = _bar(cycle=0)
	b_a.lorenz(POOL, spacing=0.25, velocity=(60, 108), duration=0.22)
	p_b, b_b = _bar(cycle=0)
	b_b.lorenz(POOL, spacing=0.25, velocity=(60, 108), duration=0.22)
	assert _notes(p_a) == _notes(p_b)

	# Consecutive cycles continue the trajectory rather than repeating cycle 0.
	p_next, b_next = _bar(cycle=1)
	b_next.lorenz(POOL, spacing=0.25, velocity=(60, 108), duration=0.22)
	assert _notes(p_a) != _notes(p_next)

	# Sensitive dependence: x0=0.1 vs x0=0.100001 diverge on cycle 1.
	p_x1, b_x1 = _bar(cycle=1)
	b_x1.lorenz(POOL, spacing=0.25, x0=0.1)
	p_x2, b_x2 = _bar(cycle=1)
	b_x2.lorenz(POOL, spacing=0.25, x0=0.100001)
	assert _notes(p_x1) != _notes(p_x2)


if __name__ == "__main__":

	_check_contracts()

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
	assert pathlib.Path(OUTPUT_MIDI).exists()
