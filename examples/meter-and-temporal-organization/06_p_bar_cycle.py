"""Didactic example 06 - p.bar_cycle musical bar periodicity.

Focuses on ``PatternBuilder.bar_cycle(length)`` and its ``BarCycle`` result:

- ``length``: Positive integer cycle length in musical bars (``>= 1``). Wraps
  ``p.bar % length``, independent of pattern length.
- ``.bar``: Zero-based bar index within the cycle (``0`` .. ``length - 1``).
- ``.first``: ``True`` on the first bar (``bar == 0``).
- ``.last``: ``True`` on the last bar (``bar == length - 1``).
- ``.progress``: Fractional progress ``bar / length`` (reaches
  ``(length - 1) / length``, not ``1.0``).

Runs two patterns using ``p.bar_cycle(4)`` and ``p.bar_cycle(8)``, triggering
distinct accents/fills on ``.first`` and ``.last`` and mapping ``.progress``
linearly to MIDI velocity on intermediate bars.

Renders 16 bars to ``06_p_bar_cycle.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

FOUR_BAR_CHANNEL = 1
EIGHT_BAR_CHANNEL = 2

composition = subsequence.Composition(bpm=120, time_signature=(4, 4), seed=42)

four_bar_progress: list[float] = []
eight_bar_progress: list[float] = []
validation_checked = False


@composition.pattern(channel=FOUR_BAR_CHANNEL, bars=1)
def cycle_four (p: subsequence.PatternBuilder) -> None:

	"""Accent .first, fill .last, and crescendo intermediate bars over a 4-bar cycle."""

	global validation_checked

	if not validation_checked:
		validation_checked = True
		try:
			p.bar_cycle(0)
		except ValueError:
			pass
		else:
			raise AssertionError("Expected ValueError for length < 1")

	bc = p.bar_cycle(4)
	assert bc.bar == p.bar % 4
	four_bar_progress.append(bc.progress)

	if bc.first:
		p.note(48, beat=0.0, duration=0.8, velocity=112)
	elif bc.last:
		for step in range(4):
			p.note(67 + step, beat=step * 0.5 + 2.0, duration=0.25, velocity=96 + step * 4)
	else:
		velocity = int(56 + bc.progress * 64)
		p.note(60, beat=0.0, duration=0.5, velocity=velocity)
		p.note(64, beat=2.0, duration=0.5, velocity=velocity)


@composition.pattern(channel=EIGHT_BAR_CHANNEL, beats=2)
def cycle_eight (p: subsequence.PatternBuilder) -> None:

	"""Use an 8-bar cycle on a 2-beat pattern to show independence from pattern length."""

	bc = p.bar_cycle(8)
	assert bc.bar == p.bar % 8
	eight_bar_progress.append(bc.progress)

	if bc.first:
		p.note(72, beat=0.0, duration=0.5, velocity=108)
	elif bc.last:
		p.note(79, beat=0.0, duration=0.25, velocity=104)
		p.note(76, beat=0.5, duration=0.25, velocity=98)
		p.note(72, beat=1.0, duration=0.25, velocity=92)
	else:
		velocity = int(50 + bc.progress * 64)
		p.note(67, beat=0.0, duration=0.35, velocity=velocity)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)

	assert validation_checked
	assert max(four_bar_progress) == 3 / 4
	assert max(eight_bar_progress) == 7 / 8
	assert max(four_bar_progress) < 1.0
	assert max(eight_bar_progress) < 1.0
