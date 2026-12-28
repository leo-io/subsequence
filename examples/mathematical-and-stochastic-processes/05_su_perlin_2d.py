"""Didactic example 05 - su.perlin_2d and su.perlin_2d_grid.

Focuses exclusively on ``subsequence.sequence_utils.perlin_2d()`` and
``subsequence.sequence_utils.perlin_2d_grid()``:

- ``perlin_2d(x, y, seed=0)``: Single 2D Perlin noise sample in ``[0.0, 1.0]``.
- ``perlin_2d_grid(x_start, y_start, x_step, y_step, x_count, y_count, seed=0)``:
  Returns ``grid[row][col]`` with ``y_count`` rows and ``x_count`` columns.

Asserts exact element-wise equivalence
``grid[r][c] == su.perlin_2d(x_start + c * x_step, y_start + r * y_step, seed)``
and exact row/column shapes. Varies ``x_step`` (``0.08`` vs ``0.4``),
``y_step`` (``0.1`` vs ``0.8``), and dimensions (``4x16`` vs ``6x8``)
independently across four 4-bar phases (16 bars total), mapping each row
``grid[row]`` to a separate voice velocity curve.

Renders 16 bars to ``05_su_perlin_2d.mid``.
"""

import pathlib
import typing

import subsequence
import subsequence.sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

VOICE_CHANNELS = [1, 2, 3, 4, 5, 6]
VOICE_PITCHES = [36, 48, 55, 60, 67, 72]
SEED = 21

# Verify exact equivalence and shape for 4x16 grid.
grid_fine = su.perlin_2d_grid(
	x_start=0.0,
	y_start=0.0,
	x_step=0.08,
	y_step=0.1,
	x_count=16,
	y_count=4,
	seed=SEED,
)
assert len(grid_fine) == 4
assert all(len(row) == 16 for row in grid_fine)
for r in range(4):
	for c in range(16):
		expected = su.perlin_2d(0.0 + c * 0.08, 0.0 + r * 0.1, seed=SEED)
		assert grid_fine[r][c] == expected
		assert 0.0 <= grid_fine[r][c] <= 1.0

grid_coarse_x = su.perlin_2d_grid(0.0, 0.0, 0.4, 0.1, 16, 4, seed=SEED)
grid_coarse_y = su.perlin_2d_grid(0.0, 0.0, 0.08, 0.8, 16, 4, seed=SEED)
grid_6x8 = su.perlin_2d_grid(0.0, 0.0, 0.4, 0.8, 8, 6, seed=SEED)

assert len(grid_6x8) == 6
assert all(len(row) == 8 for row in grid_6x8)

composition = subsequence.Composition(bpm=116, key="C", scale="minor", seed=SEED)


def place_row (
	p: subsequence.PatternBuilder,
	row: typing.List[float],
	pitch: int,
	step_beats: float,
) -> None:

	"""Map one row of a 2D Perlin grid to a voice's velocity curve."""

	for col, val in enumerate(row):
		velocity = int(round(42 + val * 76))
		p.note(pitch=pitch, beat=col * step_beats, velocity=velocity, duration=step_beats * 0.75)


@composition.pattern(channel=1, beats=4)
def perlin_voices (p: subsequence.PatternBuilder) -> None:

	"""Vary x_step, y_step, and grid dimensions independently across 16 bars."""

	phase = p.cycle // 4

	if phase == 0:
		for r, row in enumerate(grid_fine):
			place_row(p, row, VOICE_PITCHES[r], 0.25)
	elif phase == 1:
		for r, row in enumerate(grid_coarse_x):
			place_row(p, row, VOICE_PITCHES[r], 0.25)
	elif phase == 2:
		for r, row in enumerate(grid_coarse_y):
			place_row(p, row, VOICE_PITCHES[r], 0.25)
	else:
		for r, row in enumerate(grid_6x8):
			place_row(p, row, VOICE_PITCHES[r], 0.5)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
