"""Didactic example 06 - p.legato gap-relative note lengths.

Focuses exclusively on ``PatternBuilder.legato()``:

- ``ratio``: Fraction (``0.0..1.0``) of the gap to the next onset that each
  note fills.  The gap is measured from each occupied step to the next one;
  the **final** step wraps around the loop to the first
  (``(total_pulses - pos) + first_pos``).  Durations are
  ``max(1, int(gap * ratio))`` pulses.  Only notes placed *before* the call
  are affected.

Uneven onsets ``[0.0, 0.5, 1.5, 3.0]`` in a four-beat bar (pitches ``D4 F4 A4
C5``) give gaps of ``0.5``, ``1.0``, ``1.5`` and a wrap gap of ``1.0`` beat.
Four-bar blocks alternate ``ratio=0.5`` (half-gap, mezzo-staccato) and
``ratio=1.0`` (full gap-filling legato).  Pitches, onsets and seed stay fixed.

Durations read back from ``p.placed()`` are compared with an independent gap
calculation.

Renders 16 bars to ``06_p_legato.mid``.
"""

import pathlib
import typing

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHANNEL = 1
PPQN = 960
BAR_PULSES = 4 * PPQN
ONSETS = [0.0, 0.5, 1.5, 3.0]
PITCHES = [62, 65, 69, 72]
RATIOS = [0.5, 1.0, 0.5, 1.0]

RECORD: typing.Dict[int, typing.List[subsequence.pattern.PlacedNote]] = {}

composition = subsequence.Composition(bpm=104, key="D", scale="dorian", seed=42)


@composition.pattern(channel=CHANNEL, beats=4)
def legato_line (p: subsequence.PatternBuilder) -> None:

	"""Place uneven onsets and fill a ratio of each onset gap."""

	for pitch, beat in zip(PITCHES, ONSETS):
		p.note(pitch, beat=beat, velocity=92, duration=0.1)

	p.legato(ratio=RATIOS[(p.cycle // 4) % len(RATIOS)])

	RECORD[p.cycle] = p.placed()


def check () -> None:

	"""Assert durations equal ``max(1, int(gap * ratio))`` with wrap-around."""

	positions = [int(b * PPQN) for b in ONSETS]
	gaps = [b - a for a, b in zip(positions, positions[1:])]
	gaps.append(BAR_PULSES - positions[-1] + positions[0])
	assert gaps == [480, 960, 1440, 960], gaps

	for cycle in range(16):

		ratio = RATIOS[(cycle // 4) % len(RATIOS)]
		notes = sorted(RECORD[cycle], key=lambda n: n.position)

		assert [n.position for n in notes] == positions, cycle
		assert [n.duration for n in notes] == [max(1, int(g * ratio)) for g in gaps], cycle

	assert [n.duration for n in sorted(RECORD[0], key=lambda n: n.position)] == [240, 480, 720, 480]
	assert [n.duration for n in sorted(RECORD[4], key=lambda n: n.position)] == gaps


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
	check()
	print("06_p_legato: OK")
