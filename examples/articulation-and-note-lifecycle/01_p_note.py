"""Didactic example 01 - p.note direct note placement and gate control.

Focuses exclusively on ``PatternBuilder.note()`` and every one of its
parameters:

- ``pitch``: An ``int`` MIDI number or a note-name ``str`` resolved by the
  pattern.  Here the same pitch (``A3`` = 57) is used for every onset so only
  the named parameter varies between comparisons.
- ``beat``: Onset position in beats.  Integer beats (``0.0``, ``1.0``, ``2.0``,
  ``3.0``) and fractional beats (``0.5``, ``1.75``, ``3.333``) share one bar.
  Each onset is converted to a whole pulse (960 per beat), so ``3.333`` lands
  on pulse 3199.
- ``velocity``: A fixed ``int`` (``92``) contrasted with a ``(low, high)``
  tuple (``(56, 118)``) drawn once per note from the seeded pattern RNG.
- ``duration``: Gate length in beats, swept from staccato (``0.08``) through
  tenuto (``0.95``) to overlapping (``1.5``).  Duration is independent of the
  inter-onset interval (IOI): ``1.5`` exceeds every IOI in the bar, so
  neighbouring notes overlap (or steal the voice on a monophonic synth).

Six combinations (2 velocity modes x 3 durations) run two bars each, then the
first two repeat to fill 16 bars.  Pitch, onsets and the composition seed stay
fixed throughout.  Exact onset pulses and durations are read back from
``p.placed()`` and asserted after rendering.

Renders 16 bars to ``01_p_note.mid``.
"""

import pathlib
import typing

import subsequence
import subsequence.constants.pulses

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHANNEL = 1
PITCH = 57
PPQN = 960
ONSETS = [0.0, 0.5, 1.0, 1.75, 2.0, 3.0, 3.333]

# (velocity, duration) per two-bar block.
COMBOS: typing.List[typing.Tuple[typing.Any, float]] = [
	(92, 0.08),
	(92, 0.95),
	(92, 1.5),
	((56, 118), 0.08),
	((56, 118), 0.95),
	((56, 118), 1.5),
]

RECORD: typing.Dict[int, typing.List[subsequence.pattern.PlacedNote]] = {}

composition = subsequence.Composition(bpm=120, key="A", scale="aeolian", seed=42)


@composition.pattern(channel=CHANNEL, beats=4)
def note_gate (p: subsequence.PatternBuilder) -> None:

	"""Place the same pitch on fixed onsets while velocity and duration vary."""

	velocity, duration = COMBOS[(p.cycle // 2) % len(COMBOS)]

	for beat in ONSETS:
		p.note(PITCH, beat=beat, velocity=velocity, duration=duration)

	RECORD[p.cycle] = p.placed()


def check () -> None:

	"""Assert exact onset pulses, durations and velocity ranges."""

	assert set(range(16)) <= set(RECORD), sorted(RECORD)

	for cycle in range(16):

		notes = RECORD[cycle]

		velocity, duration = COMBOS[(cycle // 2) % len(COMBOS)]
		notes = sorted(notes, key=lambda n: n.position)

		assert [n.position for n in notes] == [
			subsequence.constants.pulses.beats_to_pulses(b, PPQN) for b in ONSETS
		], cycle
		assert [n.position for n in notes][-1] == 3199, "3.333 beats must land on pulse 3199"

		expected_duration = subsequence.constants.pulses.beats_to_pulses(duration, PPQN)
		assert all(n.duration == expected_duration for n in notes), cycle
		assert all(n.pitch == PITCH for n in notes), cycle

		if isinstance(velocity, int):
			assert all(n.velocity == velocity for n in notes), cycle
		else:
			assert all(velocity[0] <= n.velocity <= velocity[1] for n in notes), cycle
			assert len({n.velocity for n in notes}) > 1, "ranged velocity should vary"

		# Duration is independent of IOI: 1.5 beats exceeds every onset gap.
		if duration == 1.5:
			gaps = [b.position - a.position for a, b in zip(notes, notes[1:])]
			assert all(n.duration > g for n, g in zip(notes, gaps)), cycle


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
	check()
	print("01_p_note: OK")
