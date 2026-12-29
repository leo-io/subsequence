"""Didactic example 08 - su.generate_legato_durations onset-relative lengths.

Demonstrates ``subsequence.sequence_utils.generate_legato_durations(hits)``
converting binary hit lists into non-wrapping onset-relative step durations
over G-mixolydian harmony and bass.

Renders 16 bars to ``08_su_generate_legato_durations.mid``.
"""

import pathlib
import typing

import subsequence
import subsequence.sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHANNEL = 1
PAD_CHANNEL = 2
HIT_LISTS: typing.List[typing.List[int]] = [
	[1, 0, 0, 0, 1, 0, 0, 0],
	[1, 1, 0, 1, 0, 0, 0, 0],
	[0, 0, 1, 0, 1, 0],
	[1, 0, 1, 0, 0, 1, 0, 0],
]

composition = subsequence.Composition(bpm=100, key="G", scale="mixolydian", seed=42)
composition.harmony(style="mixolydian", cycle_beats=4, key_pull=0.3)


@composition.pattern(channel=CHANNEL, steps=8, step_duration=0.5)
def legato_from_hits (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Convert binary hit lists into sustained non-wrapping gate lengths."""

	hits = HIT_LISTS[(p.cycle // 4) % len(HIT_LISTS)]
	durations = su.generate_legato_durations(hits)
	low = chord.bass_note(48, octave_offset=-1)
	for step, steps_long in enumerate(durations):
		if steps_long:
			p.note(low, beat=step * p.step_beats, velocity=(78, 94), duration=steps_long * p.step_beats)


@composition.pattern(channel=PAD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain gentle G-mixolydian harmony above the legato bass hits."""

	p.chord(chord, root=60, count=3, velocity=(46, 58), legato=0.92)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
