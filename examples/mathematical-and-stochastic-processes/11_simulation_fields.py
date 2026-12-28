"""Didactic example 11 - cellular automata and reaction-diffusion fields.

Demonstrates three simulation-based generators in
``subsequence.sequence_utils`` plus ``su.threshold()``:

- ``generate_cellular_automaton_1d(steps, rule=30, generation=0, seed=1)``:
  Compares rule ``30`` vs ``90`` at ``generation = 0`` vs ``generation = 4``
  with ``seed = 1``.
- ``generate_cellular_automaton_2d(rows, cols, rule="B368/S245", generation=0,
  seed=1, density=0.5)``: Uses ``4x16``, rule ``"B3/S23"``, comparing
  ``density = 0.25`` vs ``0.55``, plus an explicit 2D grid passed to ``seed=``.
- ``reaction_diffusion_1d(width, steps=1000, feed_rate=0.08, kill_rate=0.061,
  du=0.16, dv=0.08)``: Continuous V-concentrations converted to binary
  ``0/1`` gates via ``su.threshold(field, cutoff)`` at ``cutoff = 0.2`` vs
  ``0.5``.

Renders 16 bars to ``11_simulation_fields.mid``.
"""

import pathlib
import typing

import subsequence
import subsequence.sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

DRUM_CHANNEL = 10
VOICE_PITCHES = [36, 38, 42, 46]

# 1. 1D cellular automaton.
ca1d_r30_g0 = su.generate_cellular_automaton_1d(16, rule=30, generation=0, seed=1)
ca1d_r30_g4 = su.generate_cellular_automaton_1d(16, rule=30, generation=4, seed=1)
ca1d_r90_g4 = su.generate_cellular_automaton_1d(16, rule=90, generation=4, seed=1)
for row in (ca1d_r30_g0, ca1d_r30_g4, ca1d_r90_g4):
	assert len(row) == 16
	assert all(v in (0, 1) for v in row)

# 2. 2D cellular automaton.
ca2d_d25 = su.generate_cellular_automaton_2d(4, 16, rule="B3/S23", generation=2, seed=1, density=0.25)
ca2d_d55 = su.generate_cellular_automaton_2d(4, 16, rule="B3/S23", generation=2, seed=1, density=0.55)
explicit_seed_grid: typing.List[typing.List[int]] = [
	[1 if (r + c) % 3 == 0 else 0 for c in range(16)]
	for r in range(4)
]
ca2d_explicit = su.generate_cellular_automaton_2d(4, 16, rule="B3/S23", generation=1, seed=explicit_seed_grid)
for grid in (ca2d_d25, ca2d_d55, ca2d_explicit):
	assert len(grid) == 4
	assert all(len(row) == 16 and all(v in (0, 1) for v in row) for row in grid)

# 3. 1D reaction-diffusion + threshold.
rd_field = su.reaction_diffusion_1d(width=16, steps=1000)
assert len(rd_field) == 16
rd_low = su.threshold(rd_field, cutoff=0.2)
rd_high = su.threshold(rd_field, cutoff=0.5)
assert all(v in (0, 1) for v in rd_low)
assert all(v in (0, 1) for v in rd_high)

composition = subsequence.Composition(bpm=120, key="C", scale="minor", seed=1)


def play_row (p: subsequence.PatternBuilder, row: typing.List[int], pitch: int, vel: int = 92) -> None:

	"""Trigger ``pitch`` on every active ``1`` cell in ``row``."""

	for i, cell in enumerate(row):
		if cell:
			p.note(pitch=pitch, beat=i * 0.25, velocity=vel, duration=0.12)


@composition.pattern(channel=DRUM_CHANNEL, beats=4)
def simulation_part (p: subsequence.PatternBuilder) -> None:

	"""Cycle through 1D CA, 2D CA, and thresholded reaction-diffusion phases."""

	phase = p.cycle // 4

	if phase == 0:
		row = ca1d_r30_g0 if p.cycle == 0 else (ca1d_r30_g4 if p.cycle < 3 else ca1d_r90_g4)
		play_row(p, row, pitch=36, vel=98)
	elif phase == 1:
		grid = ca2d_d25 if p.cycle % 2 == 0 else ca2d_d55
		for r, row in enumerate(grid):
			play_row(p, row, pitch=VOICE_PITCHES[r], vel=86)
	elif phase == 2:
		for r, row in enumerate(ca2d_explicit):
			play_row(p, row, pitch=VOICE_PITCHES[r], vel=88)
	else:
		row = rd_low if p.cycle % 2 == 0 else rd_high
		play_row(p, row, pitch=42, vel=90)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
