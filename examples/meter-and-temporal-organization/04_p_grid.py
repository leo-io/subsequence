"""Didactic example 04 - p.grid, p.bar_beats, and p.step_beats properties.

Focuses on the read-only temporal properties on ``PatternBuilder``:

- ``p.grid``: Number of grid slots in the current pattern.
- ``p.bar_beats``: Quarter-note beats per bar for the composition's metre.
- ``p.step_beats``: Quarter-note beats per grid slot (``pattern_length / p.grid``).

Queries these properties in two metres - ``(4, 4)`` and ``(6, 8)`` - and computes
the beat offset ``step_index * p.step_beats`` for the same ``step_index=6`` in
both metres to place an accent.

Renders 16 bars of the 6/8 composition to ``04_p_grid.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHANNEL = 1
STEP_INDEX = 6


def build_metre_demo (time_signature: tuple[int, int]) -> tuple[subsequence.Composition, list[tuple[int, float, float, float]]]:

	"""Create a composition in time_signature and record grid metrics on each build."""

	comp = subsequence.Composition(bpm=120, time_signature=time_signature, seed=42)
	metrics: list[tuple[int, float, float, float]] = []

	@comp.pattern(channel=CHANNEL, bars=1)
	def grid_accent (p: subsequence.PatternBuilder) -> None:

		"""Place a steady pulse and accent step_index=6 using p.step_beats."""

		p.set_length(steps=16)
		p.set_length(comp.bar_beats)
		accent_beat = STEP_INDEX * p.step_beats
		metrics.append((p.grid, p.bar_beats, p.step_beats, accent_beat))

		assert abs(p.step_beats - (p.bar_beats / p.grid)) < 1e-9

		p.note(48, beat=0.0, duration=0.35, velocity=86)
		p.note(76, beat=accent_beat, duration=0.25, velocity=110)

	return comp, metrics


if __name__ == "__main__":

	comp_44, metrics_44 = build_metre_demo((4, 4))
	comp_68, metrics_68 = build_metre_demo((6, 8))

	comp_44.render(bars=16, filename=None, split_channels=False)
	comp_68.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)

	grid_44, bar_44, step_44, offset_44 = metrics_44[0]
	grid_68, bar_68, step_68, offset_68 = metrics_68[0]

	assert bar_44 == 4.0
	assert bar_68 == 3.0
	assert abs(offset_44 - (STEP_INDEX * step_44)) < 1e-9
	assert abs(offset_68 - (STEP_INDEX * step_68)) < 1e-9
	assert offset_44 != offset_68
