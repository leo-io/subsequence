"""Didactic example 05 - p.build_velocity_ramp easing curves.

Demonstrates ``PatternBuilder.build_velocity_ramp(low, high, shape, grid)``
cycling through all seven easing curves as simultaneous crescendo and
diminuendo arpeggios over C-major harmony and bass.

Renders 16 bars to ``05_p_build_velocity_ramp.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CH_CRESCENDO = 1
CH_DIMINUENDO = 2
BASS_CHANNEL = 3

SHAPES = [
	"linear",
	"ease_in",
	"ease_out",
	"ease_in_out",
	"exponential",
	"logarithmic",
	"s_curve",
]

composition = subsequence.Composition(bpm=120, key="C", scale="major", seed=42)
composition.harmony(progression=["Cmaj7", "Am7", "Fmaj7", "G7"], cycle_beats=4)


@composition.pattern(channel=CH_CRESCENDO, beats=4)
def crescendo_ramps (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sweep all 7 easing curves upward (36 -> 116) across chord tones."""

	shape = SHAPES[p.cycle % len(SHAPES)]
	ramp = p.build_velocity_ramp(36, 116, shape=shape, grid=16)
	p.sequence(steps=list(range(16)), pitches=chord.tones(root=60, count=4) * 4, durations=0.18, velocities=ramp)


@composition.pattern(channel=CH_DIMINUENDO, beats=4)
def diminuendo_ramps (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Counter-swell all 7 easing curves downward (116 -> 36) an octave up."""

	shape = SHAPES[p.cycle % len(SHAPES)]
	ramp = p.build_velocity_ramp(116, 36, shape=shape, grid=16)
	p.sequence(steps=list(range(16)), pitches=chord.tones(root=72, count=4) * 4, durations=0.18, velocities=ramp)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
