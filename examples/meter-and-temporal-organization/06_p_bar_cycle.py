"""Didactic example 06 - p.bar_cycle musical bar periodicity.

Demonstrates ``PatternBuilder.bar_cycle(length)`` driving downbeat accents on
``.first``, cadential fills on ``.last``, and ``.progress``-scaled velocity
swells independently across 4-bar and 8-bar periodicities.

Renders 16 bars to ``06_p_bar_cycle.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

composition = subsequence.Composition(bpm=120, time_signature=(4, 4), key="C", scale="major", seed=42)
composition.harmony(progression=["Cmaj7", "Am7", "Fmaj7", "G7"], cycle_beats=4)


@composition.pattern(channel=1, bars=1)
def cycle_four (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Accent .first, fill .last, and swell intermediate bars over 4 bars."""

	bc = p.bar_cycle(4)
	tones = chord.tones(root=60, count=4)
	if bc.first:
		p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=1.8, velocity=(96, 108))
		p.strum(chord, root=60, count=4, spacing=0.04, direction="low_to_high", velocity=(70, 84), duration=2.4)
	elif bc.last:
		for step in range(4):
			p.note(tones[step % len(tones)], beat=step * 0.5 + 2.0, duration=0.35, velocity=(82, 98))
	else:
		vel = round(56 + bc.progress * 54)
		p.note(tones[0], beat=0.0, duration=0.8, velocity=vel)
		p.note(tones[2], beat=2.0, duration=0.8, velocity=vel)


@composition.pattern(channel=2, beats=2)
def cycle_eight (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Track an 8-bar cycle independently from a 2-beat pattern."""

	bc = p.bar_cycle(8)
	tones = chord.tones(root=72, count=3)
	if bc.first:
		p.note(tones[-1], beat=0.0, duration=0.6, velocity=(88, 102))
	elif bc.last:
		p.arpeggio(tones, beat=0.0, span=1.5, spacing=0.5, velocity=(78, 94), direction="high_to_low")
	else:
		vel = round(52 + bc.progress * 56)
		p.note(tones[1], beat=0.0, duration=0.4, velocity=vel)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
