"""Didactic example 03 - between bounded variable harmonic rhythm.

Focuses on ``subsequence.between(low, high, step=None)`` and its
``HarmonicRhythm.resolve(rng)`` behaviour:

- ``low``: Minimum chord duration in beats (``2.0``).
- ``high``: Maximum chord duration in beats (``8.0``).
- ``step``: Optional quantisation grid in beats. ``between(2.0, 8.0)`` draws
  continuous float durations; ``between(2.0, 8.0, step=2.0)`` snaps every draw
  to whole multiples of ``2.0`` inside ``[2.0, 8.0]``.

Assertions confirm that stepped draws stay on the grid within ``[low, high]``,
that seeded ``random.Random`` streams reproduce identical duration sequences,
and that separate unseeded streams differ.

Renders 16 bars to ``03_between.mid``.
"""

import pathlib
import random

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CONTINUOUS_CHANNEL = 1
STEPPED_CHANNEL = 2

continuous_hr = subsequence.between(2.0, 8.0)
stepped_hr = subsequence.between(2.0, 8.0, step=2.0)

# Draw 12 durations from each with fixed seeds.
cont_a = [continuous_hr.resolve(rng) for rng in [random.Random(101)] for _ in range(12)]
cont_rng_1 = random.Random(101)
cont_rng_2 = random.Random(101)
cont_draws_1 = [continuous_hr.resolve(cont_rng_1) for _ in range(12)]
cont_draws_2 = [continuous_hr.resolve(cont_rng_2) for _ in range(12)]
assert cont_draws_1 == cont_draws_2
assert all(2.0 <= d <= 8.0 for d in cont_draws_1)

step_rng_1 = random.Random(202)
step_rng_2 = random.Random(202)
step_draws_1 = [stepped_hr.resolve(step_rng_1) for _ in range(12)]
step_draws_2 = [stepped_hr.resolve(step_rng_2) for _ in range(12)]
assert step_draws_1 == step_draws_2
assert all(2.0 <= d <= 8.0 and (d - 2.0) % 2.0 == 0.0 for d in step_draws_1)

# Unseeded runs differ in practice (compare two fresh unseeded Random instances).
unseeded_a = [continuous_hr.resolve(random.Random()) for _ in range(8)]
unseeded_b = [continuous_hr.resolve(random.Random()) for _ in range(8)]
assert unseeded_a != unseeded_b

# Clean up temporary list variable.
del cont_a

print("Continuous draws:", [round(d, 2) for d in cont_draws_1[:6]])
print("Stepped draws:   ", step_draws_1[:6])

composition = subsequence.Composition(bpm=104, key="C", scale="ionian", seed=30)
chords = [
	subsequence.parse_chord("Cmaj7"),
	subsequence.parse_chord("Am7"),
	subsequence.parse_chord("Fmaj7"),
	subsequence.parse_chord("G7"),
]


@composition.pattern(channel=CONTINUOUS_CHANNEL, beats=16)
def continuous_part (p: subsequence.PatternBuilder) -> None:

	"""Place chords using continuous durations from between(2.0, 8.0)."""

	rng = random.Random(101 + p.cycle)
	cursor = 0.0
	idx = 0
	while cursor < 16.0:
		length = min(continuous_hr.resolve(rng), 16.0 - cursor)
		p.chord(chords[idx % len(chords)], root=60, beat=cursor, duration=max(0.1, length - 0.1), velocity=76)
		cursor += length
		idx += 1


@composition.pattern(channel=STEPPED_CHANNEL, beats=16)
def stepped_part (p: subsequence.PatternBuilder) -> None:

	"""Place chords using grid-quantised durations from between(2.0, 8.0, step=2.0)."""

	rng = random.Random(202 + p.cycle)
	cursor = 0.0
	idx = 0
	while cursor < 16.0:
		length = min(stepped_hr.resolve(rng), 16.0 - cursor)
		p.chord(chords[idx % len(chords)], root=48, beat=cursor, duration=max(0.1, length - 0.1), velocity=82)
		cursor += length
		idx += 1


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
