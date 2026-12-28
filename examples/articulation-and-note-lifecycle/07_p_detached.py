"""Didactic example 07 - p.detached guaranteed gap before the next onset.

Focuses exclusively on ``PatternBuilder.detached()``:

- ``beats``: Silence (``> 0``, default ``0.05``) guaranteed before the next
  onset.  Every note's duration becomes ``max(1, gap - detached_pulses)``,
  with wrap-around for the final step.  It therefore **both shortens long
  notes and extends short notes** to ``gap - beats``.  ``beats <= 0`` raises
  ``ValueError`` (asserted below).

Uneven onsets ``[0.0, 0.5, 0.65, 2.0, 3.75]`` (pitches ``E4 G4 B4 D5 E5``)
include a tight pair with IOI ``0.15`` beats.  Each note is placed with a
deliberately mixed original duration (``1.0`` or ``0.05``) to show durations
are overwritten.  Four-bar blocks alternate ``p.detached(0.05)`` and
``p.detached(0.25)``; ``0.25`` exceeds the ``0.15`` gap (and the ``0.25`` wrap
gap leaves nothing), so those notes fall to the one-pulse floor.  Pitches,
onsets and seed stay fixed.

Renders 16 bars to ``07_p_detached.mid``.
"""

import pathlib
import typing

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHANNEL = 1
PPQN = 960
BAR_PULSES = 4 * PPQN
ONSETS = [0.0, 0.5, 0.65, 2.0, 3.75]
PITCHES = [64, 67, 71, 74, 76]
ORIGINAL = [1.0, 0.05, 1.0, 0.05, 1.0]
GAPS_BEATS = [0.05, 0.25, 0.05, 0.25]

RECORD: typing.Dict[int, typing.List[subsequence.pattern.PlacedNote]] = {}

composition = subsequence.Composition(bpm=108, key="E", scale="aeolian", seed=42)


@composition.pattern(channel=CHANNEL, beats=4)
def detached_line (p: subsequence.PatternBuilder) -> None:

	"""Place uneven onsets, then leave a fixed gap before each next onset."""

	for pitch, beat, original in zip(PITCHES, ONSETS, ORIGINAL):
		p.note(pitch, beat=beat, velocity=94, duration=original)

	p.detached(GAPS_BEATS[(p.cycle // 4) % len(GAPS_BEATS)])

	RECORD[p.cycle] = p.placed()


def check () -> None:

	"""Assert ``max(1, gap - detached_pulses)`` including wrap and the floor."""

	positions = [int(round(b * PPQN)) for b in ONSETS]
	gaps = [b - a for a, b in zip(positions, positions[1:])]
	gaps.append(BAR_PULSES - positions[-1] + positions[0])

	for cycle in range(16):

		detached = int(GAPS_BEATS[(cycle // 4) % len(GAPS_BEATS)] * PPQN)
		notes = sorted(RECORD[cycle], key=lambda n: n.position)

		assert [n.position for n in notes] == positions, cycle
		assert [n.duration for n in notes] == [max(1, g - detached) for g in gaps], cycle

	# 0.05 beat gap: the 0.05-beat original at 0.5 is extended, the 1.0 at 0.0 is shortened.
	narrow = [n.duration for n in sorted(RECORD[0], key=lambda n: n.position)]
	assert narrow[1] > int(0.05 * PPQN) and narrow[0] < PPQN

	# 0.25 beat gap: the 0.15-beat IOI and the 0.25-beat wrap gap hit the 1-pulse floor.
	wide = [n.duration for n in sorted(RECORD[4], key=lambda n: n.position)]
	assert wide[1] == 1 and wide[4] == 1, wide

	try:
		composition_less = subsequence.pattern.Pattern(channel=0, length=4)
		subsequence.PatternBuilder(composition_less, cycle=0).detached(0)
	except ValueError:
		pass
	else:
		raise AssertionError("detached(0) must raise ValueError")


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
	check()
	print("07_p_detached: OK")
