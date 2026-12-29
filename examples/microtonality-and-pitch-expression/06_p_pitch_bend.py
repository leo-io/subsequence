"""Didactic example 06 - p.pitch_bend and p.pitch_bend_ramp manual automation.

Demonstrates discrete ``pitch_bend(value, beat)`` writes and shaped
``pitch_bend_ramp()`` curves (with explicit reset to ``0.0``), framed by
gentle unbent harmony and bass.

Renders 16 bars to ``06_p_pitch_bend.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

composition = subsequence.Composition(bpm=108, key="C", scale="major", seed=42)
composition.harmony(progression=["Cmaj7", "Am7", "Fmaj7", "G7"], cycle_beats=4)


@composition.pattern(channel=1, beats=4)
def pitch_bend_automation (p: subsequence.PatternBuilder) -> None:

	"""Compare discrete pitch-wheel steps against s_curve ramps."""

	p.note(pitch=60, beat=0.0, duration=3.5, velocity=(78, 92))

	phase = p.cycle % 3
	if phase == 0:
		p.pitch_bend(-1.0, beat=0.0)
		p.pitch_bend(0.0, beat=1.0)
		p.pitch_bend(1.0, beat=2.0)
		p.pitch_bend(0.0, beat=3.75)
	elif phase == 1:
		p.pitch_bend_ramp(start=-0.5, end=0.5, beat_start=0.0, beat_end=3.0, resolution=1, shape="s_curve")
		p.pitch_bend(0.0, beat=3.75)
	else:
		p.pitch_bend_ramp(start=-0.5, end=0.5, beat_start=0.0, beat_end=3.0, resolution=4, shape="s_curve")
		p.pitch_bend(0.0, beat=3.75)


@composition.pattern(channel=2, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain quiet unbent harmony framing the bent pedal tone."""

	p.chord(chord, root=48, count=3, velocity=(46, 58), legato=0.92)


@composition.pattern(channel=3, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(78, 90))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
