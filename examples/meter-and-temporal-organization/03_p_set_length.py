"""Didactic example 03 - p.set_length beats mode versus steps mode.

Demonstrates ``PatternBuilder.set_length()`` alternating between beats mode
(``p.set_length(3.0)``, keeping ``p.grid``) and steps mode
(``p.set_length(steps=12)``, keeping ``p.step_beats``) over C-major harmony.

Renders 16 bars to ``03_p_set_length.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

composition = subsequence.Composition(bpm=120, time_signature=(4, 4), key="C", scale="major", seed=42)
composition.harmony(progression=["Cmaj7", "Am7", "Fmaj7", "G7"], cycle_beats=4)


@composition.pattern(channel=1, steps=16, step_duration=0.25)
def alternating_length (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Alternate beats mode (3.0 beats, 16 steps) and steps mode (12 steps)."""

	if p.cycle % 2 == 0:
		p.set_length(steps=16)
		p.set_length(3.0)
	else:
		p.set_length(steps=12)

	tones = chord.tones(root=60, count=4)
	for step in range(0, p.grid, 4):
		vel = (84, 98) if step == 0 else (64, 78)
		p.note(tones[(step // 4) % len(tones)], beat=step * p.step_beats, duration=p.step_beats * 0.85, velocity=vel)


@composition.pattern(channel=2, bars=1)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor the 4/4 grid underneath the shifting pattern length."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(78, 90))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
