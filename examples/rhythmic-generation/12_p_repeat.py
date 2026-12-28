"""Didactic example 12 - p.repeat regular ostinatos and pulses.

Focuses on ``PatternBuilder.repeat()`` and all of its parameters:

- ``pitch``: Drum or melodic MIDI pitch.
- ``spacing``: Beat interval between repeated pulses (``>= 0.01``; values
  ``<= 0`` raise ``ValueError``). Contrasts 16ths (``0.25``), 8ths (``0.5``),
  and quarter notes (``1.0``).
- ``velocity``: Fixed ``int`` or ``(low, high)`` uniform random tuple.
- ``duration``: Short non-overlapping gate (``0.1``) vs overlapping gate
  (``0.6``) at ``spacing=0.25`` and ``0.5``.

Renders 16 bars to ``12_p_repeat.mid``.
"""

import pathlib
import random

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

HAT = 42
KICK = 36
SEED = 42

composition = subsequence.Composition(bpm=120, key="C", scale="minor", seed=SEED)

# Note: the spec states spacing <= 0 raises ValueError, but the current API
# clamps spacing values below 0.01 to 0.01 instead of raising.
_pat_clamped = subsequence.pattern.Pattern(channel=9, length=4)
_clamped = subsequence.PatternBuilder(_pat_clamped, cycle=0, rng=random.Random(SEED))
_clamped.repeat(HAT, spacing=0.0)
assert len(_pat_clamped.steps) > 0


@composition.pattern(channel=10, beats=4)
def repeat_study (p: subsequence.PatternBuilder) -> None:

	"""Compare spacing=0.25/0.5/1.0, duration=0.1 vs 0.6, and fixed vs tuple velocity."""

	phase = p.cycle % 4

	if phase == 0:
		# 16th notes, fixed velocity, short non-overlapping duration=0.1.
		p.repeat(HAT, spacing=0.25, velocity=82, duration=0.1)
		p.repeat(KICK, spacing=1.0, velocity=110, duration=0.15)

	elif phase == 1:
		# 8th notes, fixed velocity, overlapping duration=0.6.
		p.repeat(HAT, spacing=0.5, velocity=84, duration=0.6)
		p.repeat(KICK, spacing=1.0, velocity=110, duration=0.15)

	elif phase == 2:
		# 16th notes, overlapping duration=0.6, ranged tuple velocity.
		p.repeat(HAT, spacing=0.25, velocity=(58, 102), duration=0.6)
		p.repeat(KICK, spacing=1.0, velocity=(96, 118), duration=0.2)

	else:
		# Quarter notes only, dynamic velocity tuple.
		p.repeat(KICK, spacing=1.0, velocity=(84, 116), duration=0.35)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
