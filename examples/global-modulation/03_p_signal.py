"""Didactic example 03 - p.signal vs p.c.get sampling granularity.

Focuses on the difference between bar-level and intra-bar conductor sampling:

- ``p.signal(name: str) -> float``: Convenience shorthand for
  ``p.c.get(name, p.bar * p.bar_beats)``. Samples the signal **once** at the
  current bar start, so every note inside that bar shares the same value.
- ``p.c.get(name: str, beat: float) -> float``: Reads the conductor signal at
  an explicit absolute beat time. ``p.c`` is an alias for ``p.conductor``.
  Passing ``p.start_beat + local_beat`` yields smooth intra-bar modulation.

Defines a single fast 4-beat sawtooth LFO (``"bar_ramp"``,
``cycle_beats=4.0, min_val=0.1, max_val=0.9``) and applies it inside a
4-beat pattern to two voices with identical pitches and rhythm:

1. ``bar_step_voice`` (channel 1): Uses ``p.signal("bar_ramp")`` once per bar,
   giving a flat velocity step on all four beats.
2. ``beat_ramp_voice`` (channel 2): Calls ``p.c.get("bar_ramp", p.start_beat + beat)``
   for each beat ``(0.0, 1.0, 2.0, 3.0)``, creating a crescendo inside every bar.

Renders 16 bars to ``03_p_signal.mid``.
"""

import math
import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

BAR_STEP_CHANNEL = 1
BEAT_RAMP_CHANNEL = 2

composition = subsequence.Composition(bpm=112, key="G", scale="minor", seed=33)
composition.harmony(style="aeolian_minor", cycle_beats=8, key_pull=0.3)

composition.conductor.lfo(
	name="bar_ramp",
	shape="saw",
	cycle_beats=4.0,
	min_val=0.1,
	max_val=0.9,
	phase=0.0,
)

checked_alias = False
checked_bar_vs_midbar = False


def _velocity_from_signal (level: float, low: int = 32, high: int = 120) -> int:

	"""Map a normalised signal value in [0.0, 1.0] to a MIDI velocity integer."""

	return int(round(low + level * (high - low)))


@composition.pattern(channel=BAR_STEP_CHANNEL, beats=4)
def bar_step_voice (p: subsequence.PatternBuilder) -> None:

	"""Sample bar_ramp once at bar start with p.signal() for a flat bar velocity."""

	global checked_alias

	assert p.c is p.conductor
	checked_alias = True

	bar_val = p.signal("bar_ramp")
	vel = _velocity_from_signal(bar_val)

	for beat in (0.0, 1.0, 2.0, 3.0):
		p.note(55, beat=beat, duration=0.65, velocity=vel)


@composition.pattern(channel=BEAT_RAMP_CHANNEL, beats=4)
def beat_ramp_voice (p: subsequence.PatternBuilder) -> None:

	"""Sample bar_ramp per attack with p.c.get(name, p.start_beat + beat)."""

	global checked_bar_vs_midbar

	assert p.c is not None
	bar_val = p.signal("bar_ramp")
	mid_val = p.c.get("bar_ramp", p.start_beat + 2.0)

	# p.signal() samples at bar start (0.1 for this 4-beat saw), never mid-bar (0.5).
	assert not math.isclose(bar_val, mid_val, abs_tol=1e-6)
	checked_bar_vs_midbar = True

	for beat in (0.0, 1.0, 2.0, 3.0):
		sample = p.c.get("bar_ramp", p.start_beat + beat)
		vel = _velocity_from_signal(sample)
		p.note(67, beat=beat, duration=0.65, velocity=vel)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
	assert checked_alias
	assert checked_bar_vs_midbar
