"""Didactic example 01 - su.density_to_steps probabilistic step firing.

Demonstrates ``subsequence.sequence_utils.density_to_steps(density, rng,
length)`` converting scalar densities and per-step probability profiles into
ascending 0-based step indices over C-minor harmony and bass.

Renders 16 bars to ``01_su_density_to_steps.mid``.
"""

import pathlib

import subsequence

su = subsequence.sequence_utils

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

GRID_LENGTH = 16
PROFILE = [1.0, 0.25, 0.5, 0.0] * 4

composition = subsequence.Composition(bpm=118, key="C", scale="minor", seed=42)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)


@composition.pattern(channel=10, beats=4)
def scalar_density_part (p: subsequence.PatternBuilder) -> None:

	"""Cycle scalar densities 0.25, 0.5, 0.75, and 1.0."""

	density = (0.25, 0.5, 0.75, 1.0)[p.cycle % 4]
	steps = su.density_to_steps(density, p.rng, length=GRID_LENGTH)
	if steps:
		p.sequence(steps=steps, pitches=42, velocities=(64, 84))


@composition.pattern(channel=1, beats=4)
def profile_density_part (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Roll the repeating 16-step profile across active chord tones."""

	steps = su.density_to_steps(PROFILE, p.rng)
	tones = chord.tones(root=60, count=4)
	pitches = [tones[i % len(tones)] for i in range(len(steps))]
	velocities = [66 + round(PROFILE[i] * 34) for i in steps]
	if steps:
		p.sequence(steps=steps, pitches=pitches, velocities=velocities, durations=0.22)


@composition.pattern(channel=2, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
