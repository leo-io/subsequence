"""Didactic example 01 - su.build_metric_weights hierarchical metric weights.

Demonstrates ``subsequence.sequence_utils.build_metric_weights(time_signature,
grid)`` mapping simple ``(4, 4)``, compound ``(6, 8)``, and irregular
``(7, 8)`` accent hierarchies onto velocities over C-major harmony and bass.

Renders 8 bars to ``01_su_build_metric_weights.mid``.
"""

import pathlib

import subsequence
from subsequence import sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

SIMPLE_CHANNEL = 1
COMPOUND_CHANNEL = 2
IRREGULAR_CHANNEL = 3

WEIGHTS_4_4 = su.build_metric_weights((4, 4), grid=16)
WEIGHTS_6_8 = su.build_metric_weights((6, 8), grid=12)
WEIGHTS_7_8 = su.build_metric_weights((7, 8), grid=14)

composition = subsequence.Composition(bpm=112, key="C", scale="ionian", seed=42)
composition.harmony(progression=["Cmaj7", "Am7", "Fmaj7", "G7"], cycle_beats=4)


def _vel (weight: float) -> int:

	"""Map a metric weight in [0.125, 1.0] to MIDI velocity."""

	return round(46 + weight * 66)


@composition.pattern(channel=SIMPLE_CHANNEL, beats=4)
def simple_4_4_pattern (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Play 16 subdivisions of (4, 4) accented on chord.bass_note()/tones()."""

	step = 4.0 / len(WEIGHTS_4_4)
	tones = chord.tones(root=60, count=4)
	p.sequence(range(len(WEIGHTS_4_4)), tones, grid=len(WEIGHTS_4_4), velocities=[_vel(w) for w in WEIGHTS_4_4], durations=step * 0.72)


@composition.pattern(channel=COMPOUND_CHANNEL, beats=4)
def compound_6_8_pattern (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Play 12 subdivisions of (6, 8) to contrast triple grouping."""

	step = 4.0 / len(WEIGHTS_6_8)
	low = chord.bass_note(48, octave_offset=-1)
	p.sequence(range(len(WEIGHTS_6_8)), low, grid=len(WEIGHTS_6_8), velocities=[_vel(w) for w in WEIGHTS_6_8], durations=step * 0.72)


@composition.pattern(channel=IRREGULAR_CHANNEL, beats=4)
def irregular_7_8_pattern (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Play (7, 8) on alternate bars to highlight 2+2+3 accents."""

	if p.cycle % 2 == 1:
		step = 4.0 / len(WEIGHTS_7_8)
		tones = chord.tones(root=72, count=3)
		p.sequence(range(len(WEIGHTS_7_8)), tones, grid=len(WEIGHTS_7_8), velocities=[_vel(w) for w in WEIGHTS_7_8], durations=step * 0.68)


if __name__ == "__main__":

	composition.render(bars=8, filename=OUTPUT_MIDI, split_channels=False)
