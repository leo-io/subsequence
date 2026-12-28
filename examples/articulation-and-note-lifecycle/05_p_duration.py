"""Didactic example 05 - p.duration uniform gate override.

Focuses exclusively on ``PatternBuilder.duration()``:

- ``beats``: A fixed duration (``>= 0.01``) written over **every** note
  already placed, regardless of its original length or the gap to the next
  note.  Call it after placement and before any onset-gap articulation such
  as ``legato()`` or ``detached()``.

An identical four-note phrase (``C4 E4 G4 C5`` on beats 0-3) is placed with
mixed original durations (``0.1``, ``0.5``, ``1.25``, ``0.25``).  Four-bar
blocks compare:

- Bars 1-4: no override - the original mixed durations.
- Bars 5-8: ``p.duration(0.25)`` - uniform crisp gate.
- Bars 9-12: ``p.duration(1.0)`` - uniform quarter-note gate.
- Bars 13-16: ``p.duration(0.25)`` again, confirming the result does not
  depend on the original durations.

Pitches, onsets and seed are identical in every block.  Durations are read
back from ``p.placed()`` and asserted.

Renders 16 bars to ``05_p_duration.mid``.
"""

import pathlib
import typing

import subsequence
import subsequence.constants.pulses

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHANNEL = 1
PPQN = 960
PHRASE = [(60, 0.0, 0.1), (64, 1.0, 0.5), (67, 2.0, 1.25), (72, 3.0, 0.25)]
BLOCKS: typing.List[typing.Optional[float]] = [None, 0.25, 1.0, 0.25]

RECORD: typing.Dict[int, typing.List[subsequence.pattern.PlacedNote]] = {}

composition = subsequence.Composition(bpm=112, key="C", scale="ionian", seed=42)


@composition.pattern(channel=CHANNEL, beats=4)
def phrase (p: subsequence.PatternBuilder) -> None:

	"""Place a mixed-duration phrase, then optionally override every gate."""

	for pitch, beat, original in PHRASE:
		p.note(pitch, beat=beat, velocity=96, duration=original)

	override = BLOCKS[(p.cycle // 4) % len(BLOCKS)]

	if override is not None:
		p.duration(override)

	RECORD[p.cycle] = p.placed()


def check () -> None:

	"""Assert fixed pitches/onsets and the resulting durations."""

	for cycle in range(16):

		notes = sorted(RECORD[cycle], key=lambda n: n.position)
		override = BLOCKS[(cycle // 4) % len(BLOCKS)]

		assert [n.pitch for n in notes] == [x[0] for x in PHRASE], cycle
		assert [n.position for n in notes] == [int(x[1] * PPQN) for x in PHRASE], cycle

		if override is None:
			expected = [subsequence.constants.pulses.beats_to_pulses(x[2], PPQN) for x in PHRASE]
		else:
			expected = [subsequence.constants.pulses.beats_to_pulses(override, PPQN)] * len(PHRASE)

		assert [n.duration for n in notes] == expected, (cycle, [n.duration for n in notes])


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
	check()
	print("05_p_duration: OK")
