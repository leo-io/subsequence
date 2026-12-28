"""Didactic example 10 - Euclidean and Bresenham pulse distribution.

Focuses on three raw rhythmic sequence generators in
``subsequence.sequence_utils``:

- ``generate_euclidean_sequence(steps, pulses)``: Bjorklund binary rhythm.
- ``generate_bresenham_sequence(steps, pulses)``: Bresenham line-rasterised
  binary rhythm.
- ``generate_bresenham_sequence_weighted(steps, weights)``: Assigns 100% of
  ``steps`` proportionally across the supplied voice ``weights`` with **no
  implicit rest voice** (unlike ``p.bresenham_poly``).

Compares binary Euclidean vs Bresenham on ``steps = 16`` at ``pulses = 3, 5, 7``.
Separately tests unequal weights ``[0.5, 0.25]`` (sum ``< 1.0``) and
``[0.6, 0.6, 0.2]`` (sum ``> 1.0``). Asserts exact pulse sums and step shares.

Renders 16 bars to ``10_pulse_distribution.mid``.
"""

import collections
import pathlib
import typing

import subsequence
import subsequence.sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

DRUM_CHANNEL = 10
STEPS = 16
VOICE_PITCHES = [36, 38, 42]

# Binary comparisons at pulses = 3, 5, 7.
euclidean_patterns: typing.Dict[int, typing.List[int]] = {}
bresenham_patterns: typing.Dict[int, typing.List[int]] = {}
for pulses in (3, 5, 7):
	euc = su.generate_euclidean_sequence(STEPS, pulses)
	bre = su.generate_bresenham_sequence(STEPS, pulses)
	assert len(euc) == STEPS and sum(euc) == pulses
	assert len(bre) == STEPS and sum(bre) == pulses
	euclidean_patterns[pulses] = euc
	bresenham_patterns[pulses] = bre

# Weighted Bresenham: no implicit rest voice; 100% of steps assigned.
w_under = su.generate_bresenham_sequence_weighted(STEPS, [0.5, 0.25])
w_over = su.generate_bresenham_sequence_weighted(STEPS, [0.6, 0.6, 0.2])
assert len(w_under) == STEPS
assert len(w_over) == STEPS
counts_under = collections.Counter(w_under)
counts_over = collections.Counter(w_over)
assert set(counts_under.keys()) == {0, 1}
assert set(counts_over.keys()) == {0, 1, 2}
assert sum(counts_under.values()) == STEPS
assert sum(counts_over.values()) == STEPS

composition = subsequence.Composition(bpm=120, key="C", scale="minor", seed=1)


def place_binary (p: subsequence.PatternBuilder, pattern: typing.List[int], pitch: int, vel: int) -> None:

	"""Place drum hits for every ``1`` in a binary sequence."""

	for i, hit in enumerate(pattern):
		if hit:
			p.note(pitch=pitch, beat=i * 0.25, velocity=vel, duration=0.12)


@composition.pattern(channel=DRUM_CHANNEL, beats=4)
def pulse_demo (p: subsequence.PatternBuilder) -> None:

	"""Compare Euclidean, Bresenham, and weighted Bresenham across 16 bars."""

	if p.cycle < 12:
		pulses = (3, 5, 7)[p.cycle // 4]
		if p.cycle % 2 == 0:
			place_binary(p, euclidean_patterns[pulses], pitch=36, vel=100)
		else:
			place_binary(p, bresenham_patterns[pulses], pitch=38, vel=94)
	else:
		assigned = w_under if p.cycle < 14 else w_over
		for i, voice_idx in enumerate(assigned):
			p.note(pitch=VOICE_PITCHES[voice_idx], beat=i * 0.25, velocity=90, duration=0.12)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
