"""Didactic example 01 - p.note direct note placement and gate control.

Demonstrates ``PatternBuilder.note(pitch, beat, velocity, duration)`` sweeping
staccato, tenuto, and overlapping gate lengths with fixed and ranged
``(low, high)`` velocities over A-minor harmony and bass.

Renders 16 bars to ``01_p_note.mid``.
"""

import pathlib
import typing

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHANNEL = 1
BASS_CHANNEL = 2
ONSETS = [0.0, 0.5, 1.0, 1.75, 2.0, 3.0, 3.333]
COMBOS: typing.List[typing.Tuple[typing.Any, float]] = [
	(86, 0.08),
	(86, 0.95),
	(86, 1.5),
	((56, 114), 0.08),
	((56, 114), 0.95),
	((56, 114), 1.5),
]

composition = subsequence.Composition(bpm=120, key="A", scale="aeolian", seed=42)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)


@composition.pattern(channel=CHANNEL, beats=4)
def note_gate (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Vary velocity mode and gate length across active chord tones."""

	velocity, duration = COMBOS[(p.cycle // 2) % len(COMBOS)]
	tones = chord.tones(root=57, count=4)
	for i, beat in enumerate(ONSETS):
		p.note(tones[i % len(tones)], beat=beat, velocity=velocity, duration=duration)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(78, 90))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
