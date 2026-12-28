"""Didactic example 11 - su.probability_gate stochastic binary filtering.

Focuses exclusively on ``subsequence.sequence_utils.probability_gate()``:

- ``sequence``: Binary hit list (``0``s and ``1``s). Inactive steps (``0``)
  are **never** promoted regardless of ``probability``.
- ``probability``: Either a uniform ``float`` in ``[0.0, 1.0]`` or a per-step
  ``List[float]``. Steps past the end of a short list are always kept
  (effective probability ``1.0``).
- ``rng``: ``random.Random`` instance for deterministic gating.

Renders 16 bars to ``11_su_probability_gate.mid``.
"""

import pathlib
import random

import subsequence
from subsequence import sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

DRUM_CHANNEL = 10
DRUM_MAP = {"kick": 36, "closed_hat": 42}
SOURCE = [1, 0, 1, 1, 0, 1, 0, 1, 1, 0, 1, 1, 0, 1, 0, 1]
SHORT_PROBS = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]

composition = subsequence.Composition(bpm=118, key="C", scale="minor", seed=42)


def _verify_contracts () -> None:

	"""Assert 0.0/1.0 bounds, determinism, inactive-step rule, and short list."""

	all_off = su.probability_gate(SOURCE, 0.0, random.Random(7))
	all_on = su.probability_gate(SOURCE, 1.0, random.Random(7))
	assert all_off == [0] * len(SOURCE)
	assert all_on == SOURCE

	half_a = su.probability_gate(SOURCE, 0.5, random.Random(21))
	half_b = su.probability_gate(SOURCE, 0.5, random.Random(21))
	assert half_a == half_b
	for src, out in zip(SOURCE, half_a):
		if src == 0:
			assert out == 0

	# Steps past the end of SHORT_PROBS (indices 8..15) are always kept at 1.0.
	short_gated = su.probability_gate(SOURCE, SHORT_PROBS, random.Random(7))
	assert short_gated[:8] == [0] * 8
	assert short_gated[8:] == SOURCE[8:]


_verify_contracts()


@composition.pattern(channel=DRUM_CHANNEL, beats=4, drum_note_map=DRUM_MAP)
def probability_gate_showcase (p: subsequence.PatternBuilder) -> None:

	"""Compare probability=0.0, 0.5 (seeded), 1.0, and a short probability list."""

	phase = p.cycle % 4
	if phase == 0:
		gated = su.probability_gate(SOURCE, 0.0, random.Random(21))
	elif phase == 1:
		gated = su.probability_gate(SOURCE, 0.5, random.Random(21))
	elif phase == 2:
		gated = su.probability_gate(SOURCE, 1.0, random.Random(21))
	else:
		gated = su.probability_gate(SOURCE, SHORT_PROBS, random.Random(21))

	p.hit_steps("kick", [0, 4, 8, 12], velocity=86, duration=0.25, grid=16)
	p.hit_steps("closed_hat", su.sequence_to_indices(gated), velocity=90, duration=0.125, grid=16)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
