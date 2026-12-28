"""Didactic example 05 - p.every cycle-based transformations.

Focuses on ``PatternBuilder.every(n, fn)``:

- ``n``: Positive integer cycle interval (``>= 1``). Checks
  ``self.cycle % n == 0`` (0-based cycle, so cycle ``0`` triggers immediately).
- ``fn``: Transformation callback receiving ``p`` (``Callable[[PatternBuilder], None]``).

Stacks ``p.every(2, lambda p: p.rotate(1))`` and
``p.every(4, lambda p: p.reverse())`` on a 1-bar pattern, then repeats the same
logic on a 2-bar pattern (``bars=2``) to contrast rebuild/cycle count against
musical bar count.

Renders 16 bars to ``05_p_every.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

ONE_BAR_CHANNEL = 1
TWO_BAR_CHANNEL = 2

composition = subsequence.Composition(bpm=120, time_signature=(4, 4), seed=42)

one_bar_triggers: list[tuple[int, int, str]] = []
two_bar_triggers: list[tuple[int, int, str]] = []
validation_checked = False


def place_motif (p: subsequence.PatternBuilder, base_pitch: int) -> None:

	"""Place a short asymmetric four-note motif for rotation/reversal comparison."""

	for idx, offset in enumerate((0.0, 0.5, 1.5, 2.5)):
		p.note(base_pitch + idx * 2, beat=offset, duration=0.35, velocity=82 + idx * 6)


@composition.pattern(channel=ONE_BAR_CHANNEL, bars=1)
def one_bar_every (p: subsequence.PatternBuilder) -> None:

	"""Apply rotate every 2 cycles and reverse every 4 cycles on a 1-bar pattern."""

	global validation_checked

	if not validation_checked:
		validation_checked = True
		try:
			p.every(0, lambda builder: None)
		except ValueError:
			pass
		else:
			raise AssertionError("Expected ValueError for n < 1")

	place_motif(p, base_pitch=60)

	def do_rotate (builder: subsequence.PatternBuilder) -> None:
		one_bar_triggers.append((builder.cycle, builder.bar, "rotate"))
		builder.rotate(1)

	def do_reverse (builder: subsequence.PatternBuilder) -> None:
		one_bar_triggers.append((builder.cycle, builder.bar, "reverse"))
		builder.reverse()

	p.every(2, do_rotate)
	p.every(4, do_reverse)


@composition.pattern(channel=TWO_BAR_CHANNEL, bars=2)
def two_bar_every (p: subsequence.PatternBuilder) -> None:

	"""Apply the same every() intervals on a 2-bar pattern."""

	place_motif(p, base_pitch=48)

	def do_rotate (builder: subsequence.PatternBuilder) -> None:
		two_bar_triggers.append((builder.cycle, builder.bar, "rotate"))
		builder.rotate(1)

	def do_reverse (builder: subsequence.PatternBuilder) -> None:
		two_bar_triggers.append((builder.cycle, builder.bar, "reverse"))
		builder.reverse()

	p.every(2, do_rotate)
	p.every(4, do_reverse)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)

	assert validation_checked
	# Cycle 0 triggers immediately for both n=2 and n=4.
	assert (0, 0, "rotate") in one_bar_triggers
	assert (0, 0, "reverse") in one_bar_triggers
	# On the 2-bar pattern, cycle 2 happens on musical bar 4 (not bar 2).
	assert (2, 4, "rotate") in two_bar_triggers
	assert (4, 8, "reverse") in two_bar_triggers
