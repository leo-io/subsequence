"""Didactic example 02 - su.density_warp log-odds density knob.

Demonstrates ``subsequence.sequence_utils.density_warp(value, amount)``
thinning (``< 0.5``) and thickening (``> 0.5``) both scalar densities and
rising per-step profiles over D-dorian harmony and bass.

Renders 16 bars to ``02_su_density_warp.mid``.
"""

import pathlib

import subsequence

su = subsequence.sequence_utils

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

RISING_LIST = [0.1, 0.3, 0.5, 0.7, 0.9] * 3 + [0.5]
AMOUNTS = [0.25, 0.5, 0.75, 1.0]

composition = subsequence.Composition(bpm=116, key="D", scale="dorian", seed=42)
composition.harmony(style="dorian_minor", cycle_beats=4, key_pull=0.3)


@composition.pattern(channel=10, beats=4)
def scalar_warp_part (p: subsequence.PatternBuilder) -> None:

	"""Warp scalar 0.5 across amount=0.25, 0.5, 0.75, and 1.0."""

	warped = su.density_warp(0.5, AMOUNTS[p.cycle % len(AMOUNTS)])
	steps = su.density_to_steps(warped, p.rng, length=16)
	if steps:
		p.sequence(steps=steps, pitches=42, velocities=(64, 82))


@composition.pattern(channel=1, beats=4)
def list_warp_part (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Warp the rising profile across chord tones."""

	warped = su.density_warp(RISING_LIST, (0.25, 0.5, 0.75)[p.cycle % 3])
	steps = su.density_to_steps(warped, p.rng)
	tones = chord.tones(root=62, count=4)
	if steps:
		p.sequence(steps=steps, pitches=[tones[i % len(tones)] for i in range(len(steps))], velocities=(68, 88), durations=0.22)


@composition.pattern(channel=2, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
