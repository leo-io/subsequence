"""Didactic example 04 - p.duck_map sidechain velocity multipliers.

Demonstrates ``PatternBuilder.duck_map(steps, floor=0.0, grid=None)`` for
sidechain-style dynamic interaction between a kick pattern and a bass/pad:

- ``steps``: Grid indices that trigger ducking (here ``[0, 4, 8, 12]``).
- ``floor``: Multiplier written at trigger steps (``0.0`` = full silence,
  ``0.35`` = partial sidechain pump).
- ``grid``: Output list length (defaults to ``p.grid``); compared at
  ``grid=16`` and ``grid=8``.

The kick pattern publishes the duck map via ``p.data["duck"]`` and the bass
pattern consumes it via ``p.scale_velocities(p.data["duck"])``. Pre-initialising
``composition.data["duck"]`` prevents a ``KeyError`` on cycle 0.

Renders 16 bars to ``04_p_duck_map.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CH_KICK = 10
CH_BASS_FULL = 1
CH_PAD_PARTIAL = 2

KICK_STEPS_16 = [0, 4, 8, 12]
KICK_STEPS_8 = [0, 2, 4, 6]

composition = subsequence.Composition(bpm=124, key="A", scale="minor", seed=42)
composition.data["duck"] = [1.0] * 16
composition.data["duck_partial"] = [1.0] * 16


@composition.pattern(channel=CH_KICK, beats=4)
def kick (p: subsequence.PatternBuilder) -> None:

	"""Play four-on-the-floor kick and publish full/partial duck maps."""

	p.sequence(steps=KICK_STEPS_16, pitches=36, durations=0.25, velocities=112)

	full_duck = p.duck_map(KICK_STEPS_16, floor=0.0, grid=16)
	partial_duck = p.duck_map(KICK_STEPS_16, floor=0.35, grid=16)
	grid8_duck = p.duck_map(KICK_STEPS_8, floor=0.35, grid=8)

	assert len(full_duck) == 16
	assert len(partial_duck) == 16
	assert len(grid8_duck) == 8

	for i, val in enumerate(full_duck):
		assert val == (0.0 if i in KICK_STEPS_16 else 1.0)
	for i, val in enumerate(partial_duck):
		assert val == (0.35 if i in KICK_STEPS_16 else 1.0)
	for i, val in enumerate(grid8_duck):
		assert val == (0.35 if i in KICK_STEPS_8 else 1.0)

	p.data["duck"] = full_duck
	p.data["duck_partial"] = partial_duck


@composition.pattern(channel=CH_BASS_FULL, beats=4)
def ducked_bass (p: subsequence.PatternBuilder) -> None:

	"""Apply full sidechain ducking (floor=0.0) published by the kick."""

	p.sequence(steps=list(range(16)), pitches=45, durations=0.2, velocities=96)
	p.scale_velocities(p.data["duck"], grid=16)


@composition.pattern(channel=CH_PAD_PARTIAL, beats=4)
def pumped_pad (p: subsequence.PatternBuilder) -> None:

	"""Apply partial sidechain ducking (floor=0.35) published by the kick."""

	p.sequence(steps=list(range(16)), pitches=57, durations=0.2, velocities=88)
	p.scale_velocities(p.data["duck_partial"], grid=16)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
