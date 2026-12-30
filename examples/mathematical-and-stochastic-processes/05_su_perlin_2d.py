"""Didactic example 05 - su.perlin_2d_grid.

Demonstrates ``subsequence.sequence_utils.perlin_2d_grid()`` mapping rows of a
moving 2D gradient-noise field to independent voice velocities. Four
sections vary ``x_step``, ``y_step``, and grid shape.

Renders 16 bars to ``05_su_perlin_2d.mid``.
"""

import pathlib

import subsequence
import subsequence.sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

SEED = 21

# Horizontal spacing, vertical spacing, steps per bar, number of voices.
GRIDS = {
	"fine_grid": (0.08, 0.1, 16, 4),
	"coarse_x": (0.4, 0.1, 16, 4),
	"coarse_y": (0.08, 0.8, 16, 4),
	"wide_6x8": (0.4, 0.8, 8, 6),
}

composition = subsequence.Composition(bpm=116, key="C", scale="minor", seed=SEED)
composition.harmony(progression=["i", "VI", "III", "VII"], cycle_beats=4)
composition.form([subsequence.Section(name, bars=4) for name in GRIDS], loop=True)


@composition.pattern(channel=1, beats=4)
def perlin_voices (p, chord):

	"""Map each 2D Perlin row to a spread chord voice's velocity curve."""

	dx, dy, steps, voices = GRIDS[p.section.name]
	start = p.section.bar * steps * dx
	grid = su.perlin_2d_grid(start, 0.0, dx, dy, steps, voices, seed=SEED)
	voice_pitches = chord.tones(root=48, count=3) + chord.tones(root=60, count=3)
	for pitch, row in zip(voice_pitches, grid):
		p.sequence(range(steps), pitch, grid=steps, velocities=[round(42 + v * 70) for v in row], durations=0.72 * p.bar_beats / steps)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
