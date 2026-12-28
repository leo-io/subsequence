"""Didactic example 02 - comp.conductor.lfo periodic global oscillators.

Focuses on ``Composition.conductor.lfo()`` and every one of its parameters:

- ``name``: Identifier used to read the oscillator via ``p.signal(name)`` or
  ``comp.conductor.get(name, beat)``.
- ``shape``: Waveform shape - must be one of ``"sine"``, ``"triangle"``,
  ``"saw"``, or ``"square"``. Any other value raises ``ValueError``.
- ``cycle_beats``: Beats per full oscillator period (must be positive;
  ``cycle_beats <= 0`` raises ``ValueError``).
- ``min_val``: Lower bound of the output range (default ``0.0``).
- ``max_val``: Upper bound of the output range (default ``1.0``).
- ``phase``: Normalised cycle fraction offset (``0.0..1.0``); evaluated as
  ``progress = (beat / cycle_beats + phase) % 1.0``.

Registers oscillators sharing ``min_val=0.1, max_val=0.9`` to compare:

1. All 4 valid waveforms (``"sine"``, ``"triangle"``, ``"saw"``, ``"square"``)
   at ``cycle_beats=16.0, phase=0.0``.
2. Cycle length variation (``"sine_fast"`` with ``cycle_beats=8.0`` vs
   ``"sine"`` with ``cycle_beats=16.0``).
3. Phase offsets (``0.0`` vs ``0.25`` vs ``0.5``) on a 16-beat sine LFO.

Renders 16 bars to ``02_comp_conductor_lfo.mid``.
"""

import math
import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

SINE_CHANNEL = 1
TRIANGLE_CHANNEL = 2
SAW_CHANNEL = 3
SQUARE_CHANNEL = 4

composition = subsequence.Composition(bpm=116, key="D", scale="dorian", seed=22)
composition.harmony(style="dorian_minor", cycle_beats=8, key_pull=0.3)

cond = composition.conductor
MIN_VAL = 0.1
MAX_VAL = 0.9

# 1. All four valid waveforms at cycle_beats=16.0, phase=0.0.
cond.lfo("sine", shape="sine", cycle_beats=16.0, min_val=MIN_VAL, max_val=MAX_VAL, phase=0.0)
cond.lfo("triangle", shape="triangle", cycle_beats=16.0, min_val=MIN_VAL, max_val=MAX_VAL, phase=0.0)
cond.lfo("saw", shape="saw", cycle_beats=16.0, min_val=MIN_VAL, max_val=MAX_VAL, phase=0.0)
cond.lfo("square", shape="square", cycle_beats=16.0, min_val=MIN_VAL, max_val=MAX_VAL, phase=0.0)

# 2. Cycle length comparison: 8.0 vs 16.0 beats.
cond.lfo("sine_fast", shape="sine", cycle_beats=8.0, min_val=MIN_VAL, max_val=MAX_VAL, phase=0.0)

# 3. Phase offset comparison: 0.0 vs 0.25 vs 0.5.
cond.lfo("sine_q", shape="sine", cycle_beats=16.0, min_val=MIN_VAL, max_val=MAX_VAL, phase=0.25)
cond.lfo("sine_half", shape="sine", cycle_beats=16.0, min_val=MIN_VAL, max_val=MAX_VAL, phase=0.5)

# Assert quarter-cycle offsets (0, 0.25*T, 0.5*T, 0.75*T, T) for T = 16.0.
T = 16.0
MID = 0.5

# sine: mid -> max -> mid -> min -> mid
for beat, expected in [(0.0, MID), (0.25 * T, MAX_VAL), (0.5 * T, MID), (0.75 * T, MIN_VAL), (T, MID)]:
	assert math.isclose(cond.get("sine", beat), expected, abs_tol=1e-9)

# triangle: min -> mid -> max -> mid -> min
for beat, expected in [(0.0, MIN_VAL), (0.25 * T, MID), (0.5 * T, MAX_VAL), (0.75 * T, MID), (T, MIN_VAL)]:
	assert math.isclose(cond.get("triangle", beat), expected, abs_tol=1e-9)

# saw: min -> 0.3 -> mid -> 0.7 -> wraps to min
for beat, expected in [(0.0, MIN_VAL), (0.25 * T, 0.3), (0.5 * T, MID), (0.75 * T, 0.7), (T, MIN_VAL)]:
	assert math.isclose(cond.get("saw", beat), expected, abs_tol=1e-9)

# square: max -> max -> min -> min -> wraps to max
for beat, expected in [(0.0, MAX_VAL), (0.25 * T, MAX_VAL), (0.5 * T, MIN_VAL), (0.75 * T, MIN_VAL), (T, MAX_VAL)]:
	assert math.isclose(cond.get("square", beat), expected, abs_tol=1e-9)

# Cycle length 8.0 completes a full cycle by beat 8.0 and peaks at beat 2.0.
assert math.isclose(cond.get("sine_fast", 2.0), MAX_VAL, abs_tol=1e-9)
assert math.isclose(cond.get("sine_fast", 6.0), MIN_VAL, abs_tol=1e-9)
assert math.isclose(cond.get("sine_fast", 8.0), MID, abs_tol=1e-9)

# Phase offsets shift the sine waveform by exact fractions of T.
assert math.isclose(cond.get("sine_q", 0.0), MAX_VAL, abs_tol=1e-9)
assert math.isclose(cond.get("sine_q", 4.0), MID, abs_tol=1e-9)
assert math.isclose(cond.get("sine_half", 0.0), MID, abs_tol=1e-9)
assert math.isclose(cond.get("sine_half", 4.0), MIN_VAL, abs_tol=1e-9)

# Invalid cycle_beats and shape raise ValueError.
try:
	cond.lfo("bad_cycle", cycle_beats=0.0)
	raise AssertionError("Expected ValueError for cycle_beats <= 0")
except ValueError:
	pass

try:
	cond.lfo("bad_shape", shape="pulse")
	raise AssertionError("Expected ValueError for unknown LFO shape")
except ValueError:
	pass


def _velocity_from_signal (level: float, low: int = 36, high: int = 118) -> int:

	"""Map a normalised signal value in [0.0, 1.0] to a MIDI velocity integer."""

	return int(round(low + level * (high - low)))


@composition.pattern(channel=SINE_CHANNEL, beats=4)
def sine_voice (p: subsequence.PatternBuilder) -> None:

	"""Fixed pitch repeated each bar, modulated by the sine LFO."""

	vel = _velocity_from_signal(p.signal("sine"))
	p.note(62, beat=0.0, duration=0.8, velocity=vel)
	p.note(69, beat=2.0, duration=0.8, velocity=vel)


@composition.pattern(channel=TRIANGLE_CHANNEL, beats=4)
def triangle_voice (p: subsequence.PatternBuilder) -> None:

	"""Fixed pitch repeated each bar, modulated by the triangle LFO."""

	vel = _velocity_from_signal(p.signal("triangle"))
	p.note(50, beat=0.0, duration=0.9, velocity=vel)
	p.note(57, beat=2.0, duration=0.9, velocity=vel)


@composition.pattern(channel=SAW_CHANNEL, beats=4)
def saw_voice (p: subsequence.PatternBuilder) -> None:

	"""Fixed pitch repeated each bar, modulated by the saw LFO."""

	vel = _velocity_from_signal(p.signal("saw"))
	p.note(65, beat=1.0, duration=0.7, velocity=vel)
	p.note(72, beat=3.0, duration=0.7, velocity=vel)


@composition.pattern(channel=SQUARE_CHANNEL, beats=4)
def square_voice (p: subsequence.PatternBuilder) -> None:

	"""Fixed pitch repeated each bar, modulated by the square LFO."""

	vel = _velocity_from_signal(p.signal("square"))
	p.note(45, beat=0.5, duration=0.5, velocity=vel)
	p.note(45, beat=2.5, duration=0.5, velocity=vel)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
