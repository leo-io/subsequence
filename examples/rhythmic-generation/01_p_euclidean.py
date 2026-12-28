"""Didactic example 01 - p.euclidean Bjorklund pulse distribution.

Focuses on ``PatternBuilder.euclidean()`` and every one of its parameters
on a fixed 16-step grid:

- ``pitch``: Drum MIDI note (kick ``36``, snare ``38``, hi-hat ``42``).
- ``pulses``: Number of hits distributed as evenly as possible across
  ``p.grid`` steps via Bjorklund's algorithm (contrasting ``3``, ``5``, and
  ``8`` pulses on a 16-step bar).
- ``velocity``: Fixed ``int`` velocity (default ``100``).
- ``duration``: Gate length in beats (default ``0.1``).
- ``probability``: Per-step trigger probability (``1.0`` vs ``0.6`` under a
  fixed ``seed``).
- ``no_overlap``: When ``True``, skips steps where a note of the **same
  pitch** already exists (demonstrated against a preplaced anchor on step ``0``
  and step ``4``).
- ``seed`` and ``rng``: Fixed seed for deterministic probability rolls.

Renders 16 bars to ``01_p_euclidean.mid``.
"""

import pathlib
import random

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

KICK = 36
SNARE = 38
HAT = 42
GRID = 16
SEED = 42

composition = subsequence.Composition(bpm=118, key="C", scale="minor", seed=SEED)


def _collect_steps (pulses: int, anchor_steps: list[int], probability: float = 1.0, no_overlap: bool = False, seed: int = SEED) -> list[int]:

	"""Return sorted 0-based step indices emitted by euclidean for verification."""

	pat = subsequence.pattern.Pattern(channel=9, length=4)
	probe = subsequence.PatternBuilder(pat, cycle=0, default_grid=GRID, rng=random.Random(seed))
	if anchor_steps:
		probe.hit_steps(KICK, anchor_steps, velocity=115, duration=0.1)
	before = {pulse: len(step.notes) for pulse, step in pat.steps.items()}
	probe.euclidean(KICK, pulses=pulses, velocity=100, duration=0.1, probability=probability, no_overlap=no_overlap, seed=seed)
	return [int(round((pulse / pat.pulses_per_beat) * GRID / 4.0)) for pulse, step in sorted(pat.steps.items()) for _ in range(len(step.notes) - before.get(pulse, 0))]


# Verify Bjorklund pulse counts and no_overlap behaviour against step 0 anchor.
assert len(_collect_steps(3, [])) == 3
assert len(_collect_steps(5, [])) == 5
assert len(_collect_steps(8, [])) == 8
assert 0 in _collect_steps(5, [0], no_overlap=False)
assert 0 not in _collect_steps(5, [0], no_overlap=True)
assert len(_collect_steps(8, [], probability=0.6, seed=SEED)) < 8


@composition.pattern(channel=10, beats=4)
def euclidean_study (p: subsequence.PatternBuilder) -> None:

	"""Compare pulses=3/5/8, probability=1.0 vs 0.6, and no_overlap=False vs True."""

	phase = p.cycle % 4

	# Fixed anchor on step 0 and step 4 to isolate no_overlap behaviour.
	p.hit_steps(KICK, [0, 4], velocity=118, duration=0.1)

	if phase == 0:
		# 3 pulses on 16 steps (tresillo-like), full probability.
		p.euclidean(KICK, pulses=3, velocity=100, duration=0.1, probability=1.0, no_overlap=False, seed=SEED)
		p.euclidean(HAT, pulses=8, velocity=72, duration=0.08, probability=1.0, no_overlap=False, seed=SEED)

	elif phase == 1:
		# 5 pulses on 16 steps (cinquillo-like), full probability.
		p.euclidean(KICK, pulses=5, velocity=100, duration=0.1, probability=1.0, no_overlap=False, seed=SEED)
		p.euclidean(SNARE, pulses=3, velocity=88, duration=0.1, probability=1.0, no_overlap=False, seed=SEED)

	elif phase == 2:
		# 8 pulses on 16 steps with probability=0.6 under fixed seed.
		p.euclidean(KICK, pulses=8, velocity=96, duration=0.1, probability=0.6, no_overlap=False, seed=SEED)
		p.euclidean(HAT, pulses=8, velocity=74, duration=0.08, probability=0.6, no_overlap=False, seed=SEED)

	else:
		# no_overlap=True skips anchor steps 0 and 4 for the same pitch (KICK).
		p.euclidean(KICK, pulses=5, velocity=100, duration=0.1, probability=1.0, no_overlap=True, seed=SEED)
		p.euclidean(SNARE, pulses=5, velocity=88, duration=0.1, probability=1.0, no_overlap=False, seed=SEED)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
