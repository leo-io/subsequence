"""Didactic example 07 - Motif.answer call-and-response tail re-aiming.

Focuses on ``Motif.answer()`` and its single parameter:

- ``to: Union[int, Degree] = 1``: Re-aims the **last pitched event** (skipping
  any trailing rests) to the specified scale degree. An ``int`` keeps the
  original note's octave; a ``Degree`` also specifies octave and accidental.

``answer()`` accepts degree content only: absolute MIDI and drum motifs raise
``TypeError``. All preceding pitched events and trailing rests remain
untouched.

Renders 16 bars to ``07_motif_answer.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

MOTIF_CHANNEL = 1

composition = subsequence.Composition(bpm=112, key="F", scale="major", seed=42)
composition.harmony(style="functional_major", cycle_beats=4, key_pull=0.25)

# Ends with a trailing rest slot at beat 3.0.
call = subsequence.Motif.degrees(
	[1, 3, 4, None],
	beats=[0.0, 1.0, 2.0, 3.0],
	velocities=[94, 82, 88, 0],
	durations=[0.85, 0.85, 0.85, 1.0],
	length=4.0,
)
original_events = call.events

open_question = call.answer(to=5)
closed_answer = call.answer(to=1)
octave_answer = call.answer(to=subsequence.Degree(1, octave=1))

assert call.events == original_events
assert open_question.length == 4.0
assert open_question.events[:-1] == call.events[:-1]
assert open_question.events[-1].beat == 2.0
assert open_question.events[-1].pitch == subsequence.Degree(5)
assert closed_answer.events[-1].pitch == subsequence.Degree(1)
assert octave_answer.events[-1].pitch == subsequence.Degree(1, octave=1)

# Non-degree content must raise TypeError.
for bad_motif in (
	subsequence.Motif.notes([60, 64, 65], length=4.0),
	subsequence.Motif.hits("kick", [0.0, 2.0], length=4.0),
):
	try:
		bad_motif.answer(to=1)
	except TypeError:
		pass
	else:
		raise AssertionError("Expected TypeError for non-degree answer()")

phrase_cycle = [call, open_question, call, closed_answer, call, open_question, call, octave_answer]


@composition.pattern(channel=MOTIF_CHANNEL, beats=4)
def call_response (p: subsequence.PatternBuilder) -> None:

	"""Alternate the call with open (5), closed (1), and octave-up (Degree(1, octave=1)) answers."""

	p.motif(phrase_cycle[p.cycle % len(phrase_cycle)], root=65, fit=0.0)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
