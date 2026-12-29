"""Higher-level musical composition example 01 - thematic dialogue.

Demonstrates composing ``Motif.answer()``, ``Phrase.develop()``, ``period()``,
and ``comp.section_motifs()`` into a call-and-response dialogue across two
8-bar sections, supported by voice-led harmony and bass.

Renders 16 bars to ``01_dialogue.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CALL_CHANNEL = 1
REPLY_CHANNEL = 2
CHORD_CHANNEL = 3

composition = subsequence.Composition(bpm=112, key="C", scale="major", seed=11)
composition.harmony(style="functional_major", cycle_beats=4, key_pull=0.45)
composition.form([
	subsequence.Section("exposition", bars=8, energy=0.55),
	subsequence.Section("resolution", bars=8, energy=0.75),
])

CALL = subsequence.Motif.degrees(
	[1, 3, 5, 4],
	beats=[0.0, 1.0, 2.0, 3.0],
	velocities=[92, 80, 88, 76],
	durations=0.75,
	length=4.0,
)
OPEN_ANSWER = CALL.answer(to=5)
CLOSED_ANSWER = CALL.answer(to=1)
ANTECEDENT = subsequence.Phrase.develop(CALL, bars=4, plan=["a", "a", "b", "c"], seed=11)
FULL_PERIOD = subsequence.period(ANTECEDENT, cadence="strong", beats_per_bar=4.0)

composition.section_motifs("exposition", ANTECEDENT, part="call")
composition.section_motifs("exposition", subsequence.Phrase([subsequence.Motif.empty(), OPEN_ANSWER, subsequence.Motif.empty(), CLOSED_ANSWER]), part="reply")
composition.section_motifs("resolution", FULL_PERIOD, part="call")
composition.section_motifs("resolution", subsequence.Phrase([OPEN_ANSWER, subsequence.Motif.empty(), OPEN_ANSWER.transpose(steps=1), CLOSED_ANSWER]), part="reply")

composition.phrase_part(channel=CALL_CHANNEL, part="call", root=60, beats=4, velocity=(78, 94), fit=0.0)
composition.phrase_part(channel=REPLY_CHANNEL, part="reply", root=67, beats=4, velocity=(66, 82), fit=0.0)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Support the thematic dialogue with warm voice-led harmony."""

	p.strum(chord, root=48, count=4, spacing=0.04, direction="low_to_high", velocity=(48, 62), legato=0.92)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
