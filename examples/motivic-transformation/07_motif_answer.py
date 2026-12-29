"""Didactic example 07 - Motif.answer call-and-response tail re-aiming.

Demonstrates ``Motif.answer(to=...)`` re-aiming the final pitched event
(skipping trailing rests) to degree ``5`` (open question), degree ``1``
(closed answer), and ``Degree(1, octave=1)`` (octave-up resolution).

Renders 16 bars to ``07_motif_answer.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

MOTIF_CHANNEL = 1
CHORD_CHANNEL = 2
BASS_CHANNEL = 3

composition = subsequence.Composition(bpm=112, key="F", scale="major", seed=42)
composition.harmony(style="functional_major", cycle_beats=4, key_pull=0.25)

CALL = subsequence.Motif.degrees(
	[1, 3, 4, None],
	beats=[0.0, 1.0, 2.0, 3.0],
	velocities=[92, 80, 86, 0],
	durations=[0.85, 0.85, 0.85, 1.0],
	length=4.0,
)
PHRASE_CYCLE = [
	CALL,
	CALL.answer(to=5),
	CALL,
	CALL.answer(to=1),
	CALL,
	CALL.answer(to=5),
	CALL,
	CALL.answer(to=subsequence.Degree(1, octave=1)),
]


@composition.pattern(channel=MOTIF_CHANNEL, beats=4)
def call_response (p: subsequence.PatternBuilder) -> None:

	"""Alternate the call with open, closed, and octave-up answers."""

	p.motif(PHRASE_CYCLE[p.cycle % len(PHRASE_CYCLE)], root=65, fit=0.0)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain warm F-major harmony framing each call and answer."""

	p.chord(chord, root=48, count=3, velocity=(48, 60), legato=0.92)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
