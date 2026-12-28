"""Didactic example 03 - p.dropout uniform probabilistic removal.

Focuses exclusively on ``PatternBuilder.dropout()`` and its parameters:

- ``probability``: Chance (``0.0`` to ``1.0``) of removing each occupied
  pulse position uniformly, ignoring metric strength.
- ``seed``: Fixes the random stream for a single call.
- ``rng``: Explicit ``random.Random`` instance (overrides ``seed=``).

On an identical 16-step pattern with fixed ``seed``, compares
``probability=0.0`` (all 16 survive), ``0.5`` (stochastic thinning), and
``1.0`` (all removed), asserting that surviving onsets form a subset of the
original onsets with identical timing.

Renders 16 bars to ``03_p_dropout.mid``.
"""

import pathlib
import random

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

DRUM_CHANNEL = 10
DRUM_MAP = {"closed_hat": 42}

composition = subsequence.Composition(bpm=118, key="C", scale="minor", seed=42)


def _base_sixteenths (p: subsequence.PatternBuilder) -> None:

	"""Place a uniform 16-step closed hi-hat pattern."""

	p.hit_steps("closed_hat", list(range(16)), velocity=84, duration=0.125, grid=16)


def _verify_contracts () -> None:

	"""Assert 0.0 identity, 0.5 subset determinism, and 1.0 total removal."""

	def run_dropout (probability: float, seed: int = 19) -> set:

		b = subsequence.PatternBuilder(
			subsequence.pattern.Pattern(channel=DRUM_CHANNEL, length=4.0),
			cycle=0,
			drum_note_map=DRUM_MAP,
		)
		_base_sixteenths(b)
		b.dropout(probability=probability, seed=seed)
		return set(b._pattern.steps.keys())

	all_onsets = run_dropout(0.0)
	half_onsets = run_dropout(0.5, seed=19)
	half_repeat = run_dropout(0.5, seed=19)
	none_onsets = run_dropout(1.0)

	assert len(all_onsets) == 16
	assert half_onsets == half_repeat
	assert half_onsets.issubset(all_onsets)
	assert 0 < len(half_onsets) < 16
	assert len(none_onsets) == 0


_verify_contracts()

stream_rng = random.Random(202)


@composition.pattern(channel=DRUM_CHANNEL, beats=4, drum_note_map=DRUM_MAP)
def dropout_showcase (p: subsequence.PatternBuilder) -> None:

	"""Compare probability=0.0, 0.5 (seeded), 0.5 (rng), and 1.0."""

	_base_sixteenths(p)
	phase = p.cycle % 4

	if phase == 0:
		p.dropout(probability=0.0, seed=19)
	elif phase == 1:
		p.dropout(probability=0.5, seed=19)
	elif phase == 2:
		p.dropout(probability=0.5, rng=stream_rng)
	else:
		p.dropout(probability=1.0, seed=19)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
