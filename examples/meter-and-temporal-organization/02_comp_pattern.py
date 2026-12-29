"""Didactic example 02 - comp.pattern lengths, steps, and polymeter.

Demonstrates equivalent 4-beat cycles declared with ``beats=4``, ``bars=1``,
and ``steps=16, step_duration=0.25`` alongside a polymetric 5-step pattern
(``steps=5, step_duration=0.25``) phasing over C-major harmony.

Renders 16 bars to ``02_comp_pattern.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

composition = subsequence.Composition(bpm=120, time_signature=(4, 4), key="C", scale="major", seed=42)
composition.harmony(progression=["Cmaj7", "Am7", "Fmaj7", "G7"], cycle_beats=4)


@composition.pattern(channel=1, beats=4)
def ref_beats (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor the 4-beat cycle declared with beats=4."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=2.4, velocity=(84, 96))


@composition.pattern(channel=2, bars=1)
def ref_bars (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Backbeat chord hits declared with bars=1."""

	p.chord(chord, root=48, count=3, beat=1.0, duration=0.35, velocity=(58, 72))
	p.chord(chord, root=48, count=3, beat=3.0, duration=0.35, velocity=(56, 70))


@composition.pattern(channel=3, steps=16, step_duration=0.25)
def ref_steps (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Quarter-note chord pulse declared with steps=16, step_duration=0.25."""

	tones = chord.tones(root=60, count=4)
	for step in range(0, 16, 4):
		p.note(tones[(step // 4) % len(tones)], beat=step * p.step_beats, duration=0.22, velocity=(62, 76))


@composition.pattern(channel=4, steps=5, step_duration=0.25)
def polymetric_five (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Polymetric 5-step figure phasing against the 4/4 downbeat."""

	tones = chord.tones(root=72, count=3)
	p.note(tones[-1], beat=0.0, duration=0.18, velocity=(80, 96))
	p.note(tones[0], beat=p.step_beats * 2, duration=0.15, velocity=(60, 74))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
