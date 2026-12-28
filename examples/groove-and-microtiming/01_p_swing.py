"""Didactic example 01 - p.swing and Groove.swing timing offsets.

Focuses exclusively on ``PatternBuilder.swing()`` and ``Groove.swing()`` and
every one of their parameters:

- ``percent``: Swing amount as a percentage (useful range 50..75%, accepted
  range 50..99%; values outside raise ``ValueError``). ``50.0`` is straight,
  ``57.0`` is a moderate shuffle (the Ableton default), and ``67.0`` is
  approximately triplet swing.
- ``grid``: Grid size in **beats** (float), NOT integer steps - ``0.25`` for
  sixteenth notes and ``0.5`` for eighth notes. The pair offset formula is
  ``offset = (percent / 100.0 - 0.5) * (grid * 2)``.
- ``strength``: Scales the swing delay before rounding to whole pulses of
  ``comp.ppqn`` (default ``960``). ``0.5`` applies half the delay; ``1.0``
  applies the full swing at the given percentage.

Renders 16 bars to ``01_p_swing.mid``.
"""

import pathlib

import subsequence
import subsequence.pattern

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

DRUM_CHANNEL = 10
PPQN = 960

composition = subsequence.Composition(bpm=116, key="C", scale="major", ppqn=PPQN, seed=42)

SWING_TABLE = (
	(50.0, 0.25, 0.5),
	(50.0, 0.25, 1.0),
	(57.0, 0.25, 0.5),
	(57.0, 0.25, 1.0),
	(67.0, 0.25, 0.5),
	(67.0, 0.25, 1.0),
	(50.0, 0.5, 0.5),
	(50.0, 0.5, 1.0),
	(57.0, 0.5, 0.5),
	(57.0, 0.5, 1.0),
	(67.0, 0.5, 0.5),
	(67.0, 0.5, 1.0),
	(57.0, 0.25, 1.0),
	(67.0, 0.25, 1.0),
	(57.0, 0.5, 1.0),
	(67.0, 0.5, 1.0),
)


def _check_swing_contracts () -> None:

	"""Assert Groove.swing formula, pulse quantisation, bounds, and equivalence."""

	for percent in (50.0, 57.0, 67.0):
		for grid in (0.25, 0.5):
			groove = subsequence.Groove.swing(percent=percent, grid=grid)
			expected_offset = (percent / 100.0 - 0.5) * (grid * 2)
			assert groove.offsets[0] == 0.0
			assert abs(groove.offsets[1] - expected_offset) < 1e-12
			assert groove.grid == grid

	for bad_percent in (49.9, 99.1):
		try:
			subsequence.Groove.swing(percent=bad_percent, grid=0.25)
		except ValueError:
			pass
		else:
			raise AssertionError(f"Expected ValueError for percent={bad_percent}")

	for percent, grid, strength in ((50.0, 0.25, 1.0), (57.0, 0.25, 0.5), (57.0, 0.25, 1.0), (67.0, 0.5, 0.5)):
		direct = subsequence.pattern.Pattern(channel=DRUM_CHANNEL, length=4, pulses_per_beat=PPQN)
		via_groove = subsequence.pattern.Pattern(channel=DRUM_CHANNEL, length=4, pulses_per_beat=PPQN)

		pb_direct = subsequence.PatternBuilder(direct, cycle=0)
		pb_groove = subsequence.PatternBuilder(via_groove, cycle=0)

		steps = range(16) if grid == 0.25 else range(0, 16, 2)
		for pb in (pb_direct, pb_groove):
			pb.hit_steps(42, steps, velocity=80)

		pb_direct.swing(percent=percent, grid=grid, strength=strength)
		pb_groove.groove(subsequence.Groove.swing(percent=percent, grid=grid), strength=strength)

		direct_events = [(pulse, n.pitch, n.velocity) for pulse, st in sorted(direct.steps.items()) for n in st.notes]
		groove_events = [(pulse, n.pitch, n.velocity) for pulse, st in sorted(via_groove.steps.items()) for n in st.notes]
		assert direct_events == groove_events, f"Mismatch for percent={percent}, grid={grid}, strength={strength}"


@composition.pattern(channel=DRUM_CHANNEL, beats=4)
def swung_hats (p: subsequence.PatternBuilder) -> None:

	"""Compare percent 50/57/67 at strength 0.5/1.0 on 16th and 8th grids."""

	percent, grid, strength = SWING_TABLE[p.cycle % len(SWING_TABLE)]
	steps = range(16) if grid == 0.25 else range(0, 16, 2)

	p.hit_steps(36, [0, 8], velocity=96)
	p.hit_steps(42, steps, velocity=80)
	p.swing(percent=percent, grid=grid, strength=strength)


if __name__ == "__main__":

	_check_swing_contracts()
	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
