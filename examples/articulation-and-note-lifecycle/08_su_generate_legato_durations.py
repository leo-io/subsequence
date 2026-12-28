"""Didactic example 08 - su.generate_legato_durations onset-relative lengths.

Focuses exclusively on ``subsequence.sequence_utils.generate_legato_durations()``
(not re-exported on the package root, so it is imported from its module):

- ``hits``: A binary hit list.  Returns a ``List[int]`` of the same length:
  ``0`` on rests and, on each hit, the number of steps until the next hit.
  Unlike ``p.legato()``, the final hit sustains to ``len(hits)`` (the end of
  the list) with **no wrap-around** to the first hit; an empty list returns
  ``[]``.

Four-bar blocks compare four lists on one pattern (8 steps over 4 beats, so
``p.step_beats`` is ``0.5``), each converted with ``d * p.step_beats``:

- Bars 1-4: isolated hits ``[1, 0, 0, 0, 1, 0, 0, 0]`` -> ``[4, 0, 0, 0, 4, 0, 0, 0]``.
- Bars 5-8: adjacent hits ``[1, 1, 0, 1, 0, 0, 0, 0]`` -> ``[1, 2, 0, 5, 0, 0, 0, 0]``.
- Bars 9-12: leading silence ``[0, 0, 1, 0, 1, 0]`` -> ``[0, 0, 2, 0, 2, 0]``
  (the last hit ends at step 6 of 8, not at the first hit).
- Bars 13-16: empty ``[]`` -> ``[]`` and no notes.

Pitch (``G3`` = 55) and seed stay fixed.  Output lengths, trailing durations
and the placed note durations are asserted.

Renders 16 bars to ``08_su_generate_legato_durations.mid``.
"""

import pathlib
import typing

import subsequence
import subsequence.constants.pulses
import subsequence.sequence_utils

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHANNEL = 1
PPQN = 960
PITCH = 55

HIT_LISTS: typing.List[typing.List[int]] = [
	[1, 0, 0, 0, 1, 0, 0, 0],
	[1, 1, 0, 1, 0, 0, 0, 0],
	[0, 0, 1, 0, 1, 0],
	[],
]

RECORD: typing.Dict[int, typing.List[subsequence.pattern.PlacedNote]] = {}

composition = subsequence.Composition(bpm=100, key="G", scale="mixolydian", seed=42)


@composition.pattern(channel=CHANNEL, steps=8, step_duration=0.5)
def legato_from_hits (p: subsequence.PatternBuilder) -> None:

	"""Turn each hit list into onset-relative gate lengths."""

	hits = HIT_LISTS[(p.cycle // 4) % len(HIT_LISTS)]
	durations = subsequence.sequence_utils.generate_legato_durations(hits)

	assert len(durations) == len(hits)

	for step, steps_long in enumerate(durations):

		if steps_long:
			p.note(PITCH, beat=step * p.step_beats, velocity=92, duration=steps_long * p.step_beats)

	RECORD[p.cycle] = p.placed()


def check () -> None:

	"""Assert direct outputs, absent wrap-around and placed durations."""

	generate = subsequence.sequence_utils.generate_legato_durations

	assert generate([1, 0, 0, 0, 1, 0, 0, 0]) == [4, 0, 0, 0, 4, 0, 0, 0]
	assert generate([1, 1, 0, 1, 0, 0, 0, 0]) == [1, 2, 0, 5, 0, 0, 0, 0]
	assert generate([0, 0, 1, 0, 1, 0]) == [0, 0, 2, 0, 2, 0]
	assert generate([]) == []

	for hits in HIT_LISTS:
		assert len(generate(hits)) == len(hits)

		if any(hits):
			last = max(i for i, h in enumerate(hits) if h)
			assert generate(hits)[last] == len(hits) - last, "final hit sustains to len(hits)"

	step_pulses = PPQN // 2

	for cycle in range(16):

		hits = HIT_LISTS[(cycle // 4) % len(HIT_LISTS)]
		durations = generate(hits)
		notes = sorted(RECORD[cycle], key=lambda n: n.position)

		assert [n.position for n in notes] == [i * step_pulses for i, d in enumerate(durations) if d], cycle
		assert [n.duration for n in notes] == [d * step_pulses for d in durations if d], cycle

	assert RECORD[12] == [], "empty hit list places nothing"


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
	check()
	print("08_su_generate_legato_durations: OK")
