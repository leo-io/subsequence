"""Didactic example 07 - p.thue_morse aperiodic self-similar binary rhythm.

Focuses on ``PatternBuilder.thue_morse()`` using ``popcount(i) % 2``:

- ``pitch``: Primary voice pitch (triggered where bit is ``1``).
- ``velocity``: Velocity for ``pitch`` (default ``100``).
- ``duration``: Gate length in beats (default ``0.1``).
- ``pitch_b``: Optional complementary voice pitch (triggered where bit is ``0``).
- ``velocity_b``: Optional distinct velocity for ``pitch_b``.
- ``no_overlap``: Default ``False``.
- ``probability``: Per-step trigger probability (``1.0`` vs ``0.8``).
- ``offset``: Index offset into the Thue-Morse sequence. ``offset=0`` repeats
  identically each bar; ``offset=p.cycle * p.grid`` alternates with the exact
  bitwise complement on 8/16/32 steps; ``offset=p.cycle`` slides the window.
- ``seed`` and ``rng``: Fixed seed for reproducible probability rolls.

Renders 16 bars to ``07_p_thue_morse.mid``.
"""

import pathlib
import random

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

KICK = 36
SNARE = 38
GRID = 16
SEED = 42

composition = subsequence.Composition(bpm=120, key="C", scale="minor", seed=SEED)

# Verify exact bitwise complement between offset=0 and offset=16 on a 16-step bar.
_pat0 = subsequence.pattern.Pattern(channel=9, length=4)
_p0 = subsequence.PatternBuilder(_pat0, cycle=0, default_grid=GRID, rng=random.Random(SEED))
_p0.thue_morse(KICK, velocity=100, duration=0.1, offset=0, seed=SEED)
_s0 = {int(round((pulse / _pat0.pulses_per_beat) * GRID / 4.0)) for pulse in _pat0.steps}

_pat1 = subsequence.pattern.Pattern(channel=9, length=4)
_p1 = subsequence.PatternBuilder(_pat1, cycle=0, default_grid=GRID, rng=random.Random(SEED))
_p1.thue_morse(KICK, velocity=100, duration=0.1, offset=GRID, seed=SEED)
_s1 = {int(round((pulse / _pat1.pulses_per_beat) * GRID / 4.0)) for pulse in _pat1.steps}

assert _s0.isdisjoint(_s1)
assert _s0 | _s1 == set(range(GRID))


@composition.pattern(channel=10, beats=4)
def thue_morse_study (p: subsequence.PatternBuilder) -> None:

	"""Compare single-voice, complementary two-voice, offset modes, and probability=0.8."""

	phase = p.cycle % 4

	if phase == 0:
		# Single-voice pitch only with fixed offset=0 (repeats identically).
		p.thue_morse(KICK, velocity=100, duration=0.1, offset=0, seed=SEED)

	elif phase == 1:
		# Complementary two-voice with distinct velocity_b and fixed offset=0.
		p.thue_morse(KICK, velocity=108, duration=0.1, pitch_b=SNARE, velocity_b=74, offset=0, seed=SEED)

	elif phase == 2:
		# Advancing block offset: alternates with exact bitwise complement on 16 steps.
		p.thue_morse(KICK, velocity=108, duration=0.1, pitch_b=SNARE, velocity_b=74, offset=p.cycle * p.grid, seed=SEED)

	else:
		# Sliding window offset=p.cycle with seeded probability=0.8.
		p.thue_morse(KICK, velocity=104, duration=0.1, pitch_b=SNARE, velocity_b=72, offset=p.cycle, probability=0.8, seed=SEED)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
