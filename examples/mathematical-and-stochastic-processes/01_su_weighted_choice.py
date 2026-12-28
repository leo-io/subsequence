"""Didactic example 01 - su.weighted_choice probability-weighted selection.

Focuses exclusively on ``subsequence.sequence_utils.weighted_choice()`` and
its two parameters:

- ``options``: ``List[Tuple[T, float]]`` pairing candidate values with
  relative non-negative weights (weights need not sum to ``1.0``).
- ``rng``: An explicit ``random.Random`` stream driving selection.

Three 4-bar phases (followed by a 4-bar recap of the skewed weights, 16 bars
total) draw ``n = 64`` samples each using identical ``random.Random(SEED)``
streams:

- Phase 0 (bars 1-4): Equal weights ``[("q", 1), ("e", 1), ("s", 1)]``.
- Phase 1 (bars 5-8): Skewed weights ``[("q", 5), ("e", 3), ("s", 1)]``.
- Phase 2 (bars 9-12): Degenerate single-positive weights
  ``[("q", 0), ("e", 1), ("s", 0)]`` (must emit 100% ``"e"``).
- Phase 3 (bars 13-16): Recap of the skewed distribution for musical balance.

Each label maps to a note duration in beats (``"q": 1.0``, ``"e": 0.5``,
``"s": 0.25``). Empirical counts are printed and asserted at module load.

Renders 16 bars to ``01_su_weighted_choice.mid``.
"""

import collections
import pathlib
import random
import typing

import subsequence
import subsequence.sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
SEED = 42
SAMPLES_PER_PHASE = 64

DURATION_MAP: typing.Dict[str, float] = {
	"q": 1.0,
	"e": 0.5,
	"s": 0.25,
}

EQUAL_OPTIONS: typing.List[typing.Tuple[str, float]] = [("q", 1), ("e", 1), ("s", 1)]
SKEWED_OPTIONS: typing.List[typing.Tuple[str, float]] = [("q", 5), ("e", 3), ("s", 1)]
DEGENERATE_OPTIONS: typing.List[typing.Tuple[str, float]] = [("q", 0), ("e", 1), ("s", 0)]

PITCH_POOL = [60, 62, 63, 65, 67, 70, 72]


def draw_labels (
	options: typing.List[typing.Tuple[str, float]],
	count: int,
	seed: int,
) -> typing.List[str]:

	"""Draw ``count`` labels from ``options`` using a fresh seeded RNG."""

	rng = random.Random(seed)
	return [su.weighted_choice(options, rng) for _ in range(count)]


equal_labels = draw_labels(EQUAL_OPTIONS, SAMPLES_PER_PHASE, SEED)
skewed_labels = draw_labels(SKEWED_OPTIONS, SAMPLES_PER_PHASE, SEED)
degenerate_labels = draw_labels(DEGENERATE_OPTIONS, SAMPLES_PER_PHASE, SEED)

equal_counts = collections.Counter(equal_labels)
skewed_counts = collections.Counter(skewed_labels)
degenerate_counts = collections.Counter(degenerate_labels)

print("equal weights counts:", dict(equal_counts))
print("skewed weights counts:", dict(skewed_counts))
print("degenerate weights counts:", dict(degenerate_counts))

# Verify degenerate single-positive weights emit 100% "e".
assert degenerate_counts["e"] == SAMPLES_PER_PHASE
assert degenerate_counts["q"] == 0
assert degenerate_counts["s"] == 0
# Verify skewed weights favour "q" over "e" over "s" with this seed.
assert skewed_counts["q"] > skewed_counts["e"] > skewed_counts["s"]

composition = subsequence.Composition(bpm=116, key="C", scale="minor", seed=SEED)


def place_label_slice (
	p: subsequence.PatternBuilder,
	labels: typing.List[str],
	slice_index: int,
) -> None:

	"""Place 4 beats of notes drawn from a 16-label slice of ``labels``."""

	offset = (slice_index * 16) % len(labels)
	beat = 0.0
	idx = 0

	while beat < 4.0:
		label = labels[(offset + idx) % len(labels)]
		dur = DURATION_MAP[label]
		if beat + dur > 4.0:
			dur = 4.0 - beat
		pitch = PITCH_POOL[(slice_index * 3 + idx) % len(PITCH_POOL)]
		velocity = 92 if label == "q" else (80 if label == "e" else 68)
		p.note(pitch=pitch, beat=beat, velocity=velocity, duration=dur * 0.9)
		beat += dur
		idx += 1


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def weighted_rhythm (p: subsequence.PatternBuilder) -> None:

	"""Cycle through equal, skewed, degenerate, and skewed recap phases."""

	phase = (p.cycle // 4) % 4
	local_bar = p.cycle % 4

	if phase == 0:
		place_label_slice(p, equal_labels, local_bar)
	elif phase == 1:
		place_label_slice(p, skewed_labels, local_bar)
	elif phase == 2:
		place_label_slice(p, degenerate_labels, local_bar)
	else:
		place_label_slice(p, skewed_labels, local_bar)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
