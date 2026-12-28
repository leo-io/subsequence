"""Didactic example 04 - p.rotate cyclic metric displacement.

Focuses exclusively on ``PatternBuilder.rotate()`` and its parameters:

- ``steps``: Number of grid steps to rotate. Positive values shift **later**
  (right), wrapping hits past the end back to step ``0``; negative values
  shift **earlier** (left), wrapping step ``0`` back to the end.
- ``grid``: Grid resolution (defaults to the pattern's ``default_grid``).

Starts from an asymmetric pattern with hits near both boundaries
(``[0, 3, 14, 15]`` on ``grid=16``) and compares ``steps=+1``, ``steps=-1``,
and ``steps=16`` (exact full-turn identity).

Renders 16 bars to ``04_p_rotate.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

DRUM_CHANNEL = 10
DRUM_MAP = {"rimshot": 37}
SOURCE_STEPS = [0, 3, 14, 15]

composition = subsequence.Composition(bpm=116, key="C", scale="minor", seed=42)


def _asymmetric_pattern (p: subsequence.PatternBuilder) -> None:

	"""Place hits near both bar boundaries on a 16-step grid."""

	p.hit_steps("rimshot", SOURCE_STEPS, velocity=96, duration=0.125, grid=16)


def _occupied_steps (p: subsequence.PatternBuilder) -> list:

	"""Return sorted 16th-note step indices for occupied pulses."""

	pulses_per_step = p._pattern.pulses_per_beat / 4
	return sorted(round(pulse / pulses_per_step) for pulse in p._pattern.steps.keys())


def _verify_contracts () -> None:

	"""Assert sign convention and full-turn identity."""

	def rotated (steps: int) -> list:

		b = subsequence.PatternBuilder(
			subsequence.pattern.Pattern(channel=DRUM_CHANNEL, length=4.0),
			cycle=0,
			drum_note_map=DRUM_MAP,
		)
		_asymmetric_pattern(b)
		b.rotate(steps=steps, grid=16)
		return _occupied_steps(b)

	assert rotated(0) == SOURCE_STEPS
	assert rotated(1) == [0, 1, 4, 15]
	assert rotated(-1) == [2, 13, 14, 15]
	assert rotated(16) == SOURCE_STEPS


_verify_contracts()


@composition.pattern(channel=DRUM_CHANNEL, beats=4, drum_note_map=DRUM_MAP)
def rotate_showcase (p: subsequence.PatternBuilder) -> None:

	"""Cycle through unrotated, +1, -1, and +16 (identity)."""

	_asymmetric_pattern(p)
	phase = p.cycle % 4

	if phase == 1:
		p.rotate(steps=1, grid=16)
	elif phase == 2:
		p.rotate(steps=-1, grid=16)
	elif phase == 3:
		p.rotate(steps=16, grid=16)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
