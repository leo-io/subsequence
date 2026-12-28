"""Didactic example 02 - su.shuffled_choices urn-style selection.

Focuses exclusively on ``subsequence.sequence_utils.shuffled_choices()`` and
its three parameters:

- ``pool``: Distinct source list of items (5 pitches in C minor pentatonic).
- ``n``: Number of items to draw.
- ``rng``: An explicit ``random.Random`` stream controlling shuffle order.

Behaves like Max/MSP ``urn``: within each pass every item appears once, and
across reshuffles the last item of pass ``k`` never equals the first item of
pass ``k + 1`` (assuming distinct pool items).

Three variations across 16 bars:

- Bars 1-4: ``n = 3`` (subset strictly smaller than ``len(pool)``).
- Bars 5-8: ``n = 5`` (exact permutation equal to ``len(pool)``).
- Bars 9-16: ``n = 16`` (multiple reshuffles exceeding ``len(pool)``), with
  assertions checking every adjacent pair including pass boundaries
  (``out[4] != out[5]``, ``out[9] != out[10]``).

Renders 16 bars to ``02_su_shuffled_choices.mid``.
"""

import pathlib
import random

import subsequence
import subsequence.sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
SEED = 17
PITCH_POOL = [60, 63, 65, 67, 70]

subset_out = su.shuffled_choices(PITCH_POOL, 3, random.Random(SEED))
perm_out = su.shuffled_choices(PITCH_POOL, 5, random.Random(SEED))
multi_out = su.shuffled_choices(PITCH_POOL, 16, random.Random(SEED))

assert len(subset_out) == 3
assert set(subset_out).issubset(set(PITCH_POOL))

assert len(perm_out) == 5
assert set(perm_out) == set(PITCH_POOL)

assert len(multi_out) == 16
for i in range(len(multi_out) - 1):
	assert multi_out[i] != multi_out[i + 1], f"Immediate repeat at index {i}"

# Explicitly verify reshuffle pass boundaries.
assert multi_out[4] != multi_out[5]
assert multi_out[9] != multi_out[10]
assert set(multi_out[0:5]) == set(PITCH_POOL)
assert set(multi_out[5:10]) == set(PITCH_POOL)
assert set(multi_out[10:15]) == set(PITCH_POOL)

composition = subsequence.Composition(bpm=112, key="C", scale="minor_pentatonic", seed=SEED)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def urn_melody (p: subsequence.PatternBuilder) -> None:

	"""Play subset (n=3), exact permutation (n=5), and multi-pass (n=16) draws."""

	if p.cycle < 4:
		for i, pitch in enumerate(subset_out):
			p.note(pitch=pitch, beat=i * 1.0, velocity=86, duration=0.8)
	elif p.cycle < 8:
		for i, pitch in enumerate(perm_out):
			p.note(pitch=pitch, beat=i * 0.75, velocity=88, duration=0.6)
	else:
		# Spread the 16-note multi-pass sequence across sixteenth notes.
		offset = (p.cycle - 8) % 2
		for i in range(16):
			pitch = multi_out[(i + offset * 0) % len(multi_out)]
			velocity = 100 if i in (0, 5, 10, 15) else 76
			p.note(pitch=pitch, beat=i * 0.25, velocity=velocity, duration=0.2)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
