"""Didactic example 04 - p.grid, p.bar_beats, and p.step_beats properties.

Demonstrates ``p.grid``, ``p.bar_beats``, and ``p.step_beats`` inside a 6/8
compound metre, placing accents at ``(p.grid // 2) * p.step_beats`` over
C-major harmony and bass.

Renders 16 bars to ``04_p_grid.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

composition = subsequence.Composition(bpm=120, time_signature=(6, 8), key="C", scale="major", seed=42)
composition.harmony(progression=["Cmaj7", "Am7", "Fmaj7", "G7"], cycle_beats=3)


@composition.pattern(channel=1, bars=1)
def grid_accent (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Accent the second dotted crotchet halfway through the grid."""

	midpoint = p.grid // 2
	tones = chord.tones(root=60, count=4)
	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=p.bar_beats / 2, velocity=(82, 94))
	p.note(tones[1], beat=0.0, duration=0.8, velocity=(66, 78))
	p.note(tones[-1] + 12, beat=midpoint * p.step_beats, duration=0.45, velocity=(90, 104))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
