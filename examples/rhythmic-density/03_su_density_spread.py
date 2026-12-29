"""Didactic example 03 - su.density_spread log-odds contrast control.

Demonstrates ``subsequence.sequence_utils.density_spread(value, amount,
midpoint)`` contracting and expanding probability contrast around default
(``0.5``) and shifted (``0.25``) midpoints over F-major harmony and bass.

Renders 16 bars to ``03_su_density_spread.mid``.
"""

import pathlib

import subsequence

su = subsequence.sequence_utils

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

VALUES = [0.2, 0.5, 0.8] * 5 + [0.5]
AMOUNTS = [0.25, 0.5, 0.75]

composition = subsequence.Composition(bpm=112, key="F", scale="major", seed=42)
composition.harmony(style="functional_major", cycle_beats=4, key_pull=0.3)


@composition.pattern(channel=1, beats=4)
def default_midpoint_part (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Cycle contraction, identity, and expansion about midpoint=0.5."""

	spread = su.density_spread(VALUES, AMOUNTS[p.cycle % len(AMOUNTS)], midpoint=0.5)
	steps = su.density_to_steps(spread, p.rng)
	tones = chord.tones(root=65, count=4)
	if steps:
		p.sequence(
			steps=steps,
			pitches=[tones[i % len(tones)] for i in range(len(steps))],
			velocities=[52 + round(spread[i] * 52) for i in steps],
			durations=0.22,
		)


@composition.pattern(channel=2, beats=4)
def shifted_midpoint_part (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Pivot contrast around midpoint=0.25 an octave above."""

	spread = su.density_spread(VALUES, 0.75, midpoint=0.25)
	steps = su.density_to_steps(spread, p.rng)
	tones = chord.tones(root=77, count=3)
	if steps:
		p.sequence(
			steps=steps,
			pitches=[tones[i % len(tones)] for i in range(len(steps))],
			velocities=[50 + round(spread[i] * 48) for i in steps],
			durations=0.2,
		)


@composition.pattern(channel=3, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
