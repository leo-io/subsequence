"""Didactic example 01 - comp.conductor.line ramped global signals.

Focuses on ``Composition.conductor.line()`` and every one of its parameters:

- ``name``: Identifier used to retrieve the signal with ``p.signal(name)`` or
  ``comp.conductor.get(name, beat)``.
- ``start_val``: Initial signal value held before ``start_beat`` and emitted
  at ``start_beat``.
- ``end_val``: Target signal value reached at ``start_beat + duration_beats``
  and held thereafter when ``loop=False``.
- ``duration_beats``: Ramp duration in beats (must be positive).
- ``start_beat``: Global beat time at which the ramp begins (default ``0.0``).
- ``loop``: When ``False``, the signal holds ``end_val`` after the ramp
  completes. When ``True``, ``elapsed`` wraps modulo ``duration_beats`` so
  the ramp repeats from ``start_val``.
- ``shape``: Easing curve name string (``"linear"``, ``"ease_in"``,
  ``"ease_out"``, ``"ease_in_out"``, ``"exponential"``, ``"logarithmic"``,
  ``"s_curve"``) or any custom callable ``f(t) -> float`` mapping ``[0, 1]``
  to ``[0, 1]``. Defaults to ``"linear"``.

Registers three signals over a 16-bar (64-beat) composition with fixed note
material so velocity differences trace directly to the sampled lines:

1. ``"delayed_rise"``: Delayed non-looping linear rise
   (``start_beat=8.0, duration_beats=16.0, start_val=0.2, end_val=1.0, loop=False``).
2. ``"looping_fall"``: Looping linear fall
   (``start_beat=0.0, duration_beats=16.0, start_val=1.0, end_val=0.2, loop=True, shape="linear"``).
3. ``"eased_rise"``: Eased counterpart to the delayed rise
   (``start_beat=8.0, duration_beats=16.0, start_val=0.2, end_val=1.0, loop=False, shape="ease_in_out"``).

Renders 16 bars to ``01_comp_conductor_line.mid``.
"""

import math
import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

DELAYED_CHANNEL = 1
LOOPING_CHANNEL = 2
EASED_CHANNEL = 3

composition = subsequence.Composition(bpm=112, key="C", scale="minor", seed=11)
composition.harmony(style="aeolian_minor", cycle_beats=8, key_pull=0.3)

cond = composition.conductor
cond.line(
	name="delayed_rise",
	start_val=0.2,
	end_val=1.0,
	duration_beats=16.0,
	start_beat=8.0,
	loop=False,
	shape="linear",
)
cond.line(
	name="looping_fall",
	start_val=1.0,
	end_val=0.2,
	duration_beats=16.0,
	start_beat=0.0,
	loop=True,
	shape="linear",
)
cond.line(
	name="eased_rise",
	start_val=0.2,
	end_val=1.0,
	duration_beats=16.0,
	start_beat=8.0,
	loop=False,
	shape="ease_in_out",
)

# Verify delayed non-looping linear rise: pre-start hold, start, midpoint, endpoint, post-end hold.
assert math.isclose(cond.get("delayed_rise", 0.0), 0.2, abs_tol=1e-9)
assert math.isclose(cond.get("delayed_rise", 4.0), 0.2, abs_tol=1e-9)
assert math.isclose(cond.get("delayed_rise", 8.0), 0.2, abs_tol=1e-9)
assert math.isclose(cond.get("delayed_rise", 16.0), 0.6, abs_tol=1e-9)
assert math.isclose(cond.get("delayed_rise", 24.0), 1.0, abs_tol=1e-9)
assert math.isclose(cond.get("delayed_rise", 40.0), 1.0, abs_tol=1e-9)

# Verify looping linear fall: start, midpoint, end wrap to start_val, and first repeat midpoint.
assert math.isclose(cond.get("looping_fall", 0.0), 1.0, abs_tol=1e-9)
assert math.isclose(cond.get("looping_fall", 8.0), 0.6, abs_tol=1e-9)
assert math.isclose(cond.get("looping_fall", 16.0), 1.0, abs_tol=1e-9)
assert math.isclose(cond.get("looping_fall", 24.0), 0.6, abs_tol=1e-9)

# Verify eased counterpart: slower than linear at t=0.25, equal at midpoint, faster at t=0.75.
assert math.isclose(cond.get("eased_rise", 4.0), 0.2, abs_tol=1e-9)
assert math.isclose(cond.get("eased_rise", 8.0), 0.2, abs_tol=1e-9)
assert math.isclose(cond.get("eased_rise", 16.0), 0.6, abs_tol=1e-9)
assert math.isclose(cond.get("eased_rise", 24.0), 1.0, abs_tol=1e-9)
assert math.isclose(cond.get("eased_rise", 32.0), 1.0, abs_tol=1e-9)
assert cond.get("eased_rise", 12.0) < cond.get("delayed_rise", 12.0)
assert cond.get("eased_rise", 20.0) > cond.get("delayed_rise", 20.0)


def _velocity_from_signal (level: float, low: int = 38, high: int = 116) -> int:

	"""Map a normalised signal value in [0.0, 1.0] to a MIDI velocity integer."""

	return int(round(low + level * (high - low)))


@composition.pattern(channel=DELAYED_CHANNEL, beats=4)
def delayed_rise_voice (p: subsequence.PatternBuilder) -> None:

	"""Play a fixed arpeggio whose velocity follows the delayed linear rise."""

	vel = _velocity_from_signal(p.signal("delayed_rise"))
	p.note(60, beat=0.0, duration=0.8, velocity=vel)
	p.note(63, beat=1.0, duration=0.8, velocity=vel)
	p.note(67, beat=2.0, duration=0.8, velocity=vel)
	p.note(72, beat=3.0, duration=0.8, velocity=vel)


@composition.pattern(channel=LOOPING_CHANNEL, beats=4)
def looping_fall_voice (p: subsequence.PatternBuilder) -> None:

	"""Play a fixed bass pulse whose velocity follows the looping linear fall."""

	vel = _velocity_from_signal(p.signal("looping_fall"), low=44, high=112)
	p.note(36, beat=0.0, duration=1.5, velocity=vel)
	p.note(43, beat=2.0, duration=1.5, velocity=vel)


@composition.pattern(channel=EASED_CHANNEL, beats=4)
def eased_rise_voice (p: subsequence.PatternBuilder) -> None:

	"""Play a fixed upper ostinato whose velocity follows the eased S-curve rise."""

	vel = _velocity_from_signal(p.signal("eased_rise"))
	p.note(72, beat=0.5, duration=0.45, velocity=vel)
	p.note(75, beat=1.5, duration=0.45, velocity=vel)
	p.note(79, beat=2.5, duration=0.45, velocity=vel)
	p.note(75, beat=3.5, duration=0.45, velocity=vel)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
