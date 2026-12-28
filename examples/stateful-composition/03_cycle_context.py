"""Didactic example 03 - p.cycle, p.bar and p.start_beat temporal context.

Focuses exclusively on the three read-only clock properties on
``PatternBuilder``:

- ``p.cycle``: Rebuild count of *this* pattern (0, 1, 2, ...).
- ``p.bar``: Zero-based composition bar index at the start of this cycle.
- ``p.start_beat``: Absolute beat position from the start of the piece.

In 4/4 time across 4 musical bars (16 beats):
- A half-bar pattern (``beats=2.0``) rebuilds 8 times (``cycle=0..7``).
- A 2-bar pattern (``bars=2``) rebuilds 2 times (``cycle=0..1``).

Renders 4 bars to ``03_cycle_context.mid``.
"""

import pathlib
import typing

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

HALF_BAR_CHANNEL = 1
TWO_BAR_CHANNEL = 2

half_bar_log: typing.List[typing.Tuple[int, int, float]] = []
two_bar_log: typing.List[typing.Tuple[int, int, float]] = []

composition = subsequence.Composition(bpm=120, key="C", scale="major", seed=42)


@composition.pattern(channel=HALF_BAR_CHANNEL, beats=2.0)
def half_bar (p: subsequence.PatternBuilder) -> None:

	"""Record temporal context on every 2-beat rebuild."""

	half_bar_log.append((p.cycle, p.bar, p.start_beat))
	pitch = 60 + (p.cycle % 8) * 2
	p.note(pitch, beat=0.0, duration=0.8, velocity=84)


@composition.pattern(channel=TWO_BAR_CHANNEL, bars=2)
def two_bar (p: subsequence.PatternBuilder) -> None:

	"""Record temporal context on every 2-bar rebuild."""

	two_bar_log.append((p.cycle, p.bar, p.start_beat))
	pitch = 48 + (p.cycle % 4) * 5
	p.note(pitch, beat=0.0, duration=7.5, velocity=88)


if __name__ == "__main__":

	composition.render(bars=4, filename=OUTPUT_MIDI, split_channels=False)

	expected_half = [
		(0, 0, 0.0), (1, 0, 2.0),
		(2, 1, 4.0), (3, 1, 6.0),
		(4, 2, 8.0), (5, 2, 10.0),
		(6, 3, 12.0), (7, 3, 14.0),
	]
	expected_two = [(0, 0, 0.0), (1, 2, 8.0)]

	# Check the 4 rendered bars (render() may also pre-build one lookahead cycle).
	assert half_bar_log[:8] == expected_half, f"unexpected half_bar_log: {half_bar_log}"
	assert two_bar_log[:2] == expected_two, f"unexpected two_bar_log: {two_bar_log}"

	print("half_bar (beats=2.0):", half_bar_log[:8])
	print("two_bar  (bars=2):   ", two_bar_log[:2])
