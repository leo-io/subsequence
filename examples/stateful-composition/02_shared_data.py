"""Didactic example 02 - comp.data and p.data shared composition state.

Demonstrates ``composition.data`` / ``p.data`` coordinating two patterns on a
shared composition-wide dictionary: ``pattern_a`` publishes its occupied
sixteenth-note steps and ``pattern_b`` fills only the complement.

Renders 16 bars to ``02_shared_data.mid``.
"""

import pathlib
import typing

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

PATTERN_A_CHANNEL = 1
PATTERN_B_CHANNEL = 2
PAD_CHANNEL = 3

STEP_SETS: typing.List[typing.List[int]] = [
	[0, 3, 6, 8, 12, 14],
	[0, 2, 4, 7, 10, 13],
	[1, 4, 6, 9, 11, 15],
	[0, 3, 5, 8, 10, 12, 15],
]

composition = subsequence.Composition(bpm=120, key="D", scale="minor", seed=42)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)
composition.data["steps"] = []


@composition.pattern(channel=PATTERN_A_CHANNEL, steps=16, step_duration=0.25)
def pattern_a (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Publish occupied steps to p.data and play upper chord tones on them."""

	used = list(STEP_SETS[p.cycle % len(STEP_SETS)])
	p.data["steps"] = used
	tones = chord.tones(root=62, count=4)
	for step in used:
		p.note(tones[step % len(tones)], beat=step * 0.25, duration=0.18, velocity=(78, 94))


@composition.pattern(channel=PATTERN_B_CHANNEL, steps=16, step_duration=0.25)
def pattern_b (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Fill the complement steps in a lower register."""

	used = p.data["steps"]
	complement = [i for i in range(16) if i not in used]
	tones = chord.tones(root=50, count=3)
	for step in complement:
		p.note(tones[step % len(tones)], beat=step * 0.25, duration=0.16, velocity=(56, 70))


@composition.pattern(channel=PAD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain gentle D-minor harmony tying the hocketing voices together."""

	p.chord(chord, root=48, count=3, velocity=(44, 56), legato=0.92)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
