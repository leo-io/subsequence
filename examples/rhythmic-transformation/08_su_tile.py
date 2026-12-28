"""Didactic example 08 - su.tile cyclic sequence repetition and truncation.

Focuses exclusively on ``subsequence.sequence_utils.tile()``:

- ``sequence``: Source list of any per-step type (velocities, densities,
  pitches, binary masks).
- ``length``: Exact target length of the returned list. Repeats ``sequence``
  end-to-end and truncates to ``length``; ``length <= 0`` returns ``[]``;
  empty ``sequence`` with ``length > 0`` raises ``ValueError``.

Repeats the 3-step cell ``[100, 70, 50]`` to ``length=2``, ``6``, and ``8``,
verifying each result plus the ``length=0`` and empty-source error cases.

Renders 16 bars to ``08_su_tile.mid``.
"""

import pathlib

import subsequence
from subsequence import sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

DRUM_CHANNEL = 10
DRUM_MAP = {"kick": 36, "closed_hat": 42}
CELL = [100, 70, 50]

composition = subsequence.Composition(bpm=120, key="C", scale="minor", seed=42)


def _verify_contracts () -> None:

	"""Assert prefix truncation, exact multiples, zero length, and empty error."""

	assert su.tile(CELL, 2) == [100, 70]
	assert su.tile(CELL, 6) == [100, 70, 50, 100, 70, 50]
	assert su.tile(CELL, 8) == [100, 70, 50, 100, 70, 50, 100, 70]
	assert su.tile(CELL, 0) == []

	try:
		su.tile([], 4)
	except ValueError:
		pass
	else:
		raise AssertionError("tile([], 4) should raise ValueError")


_verify_contracts()


@composition.pattern(channel=DRUM_CHANNEL, beats=4, drum_note_map=DRUM_MAP)
def tile_showcase (p: subsequence.PatternBuilder) -> None:

	"""Use tiled 3-step velocity accents over a 16-step closed hi-hat."""

	phase = p.cycle % 4
	if phase == 0:
		vels = su.tile(CELL, 2)
	elif phase == 1:
		vels = su.tile(CELL, 6)
	elif phase == 2:
		vels = su.tile(CELL, 8)
	else:
		vels = su.tile(CELL, 16)

	for step, vel in enumerate(vels):
		p.hit_steps("closed_hat", [step], velocity=vel, duration=0.125, grid=16)

	p.hit_steps("kick", [0, 4, 8, 12], velocity=86, duration=0.25, grid=16)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
