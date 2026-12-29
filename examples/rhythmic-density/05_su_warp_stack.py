"""Didactic example 05 - su.warp_stack commutative knob stacking.

Demonstrates ``subsequence.sequence_utils.warp_stack(value, amounts)``
folding scalar knobs and per-step envelope lists over E-minor harmony, bass,
and light hat texture.

Renders 16 bars to ``05_su_warp_stack.mid``.
"""

import pathlib

import subsequence

su = subsequence.sequence_utils

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

BASE_LIST = [0.2, 0.4, 0.6, 0.8] * 4
ENVELOPE = [0.35, 0.5, 0.65, 0.8] * 4
STACKS = [[0.25, 0.75], [0.75, 0.25], [0.5], []]

composition = subsequence.Composition(bpm=122, key="E", scale="minor", seed=42)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)


@composition.pattern(channel=1, beats=4)
def stacked_knobs_part (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Cycle commutative knob stacks across active E-minor chord tones."""

	profile = su.warp_stack(BASE_LIST, STACKS[p.cycle % len(STACKS)])
	steps = su.density_to_steps(profile, p.rng)
	tones = chord.tones(root=64, count=4)
	if steps:
		p.sequence(steps=steps, pitches=[tones[i % len(tones)] for i in range(len(steps))], velocities=(68, 86), durations=0.22)


@composition.pattern(channel=2, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


@composition.pattern(channel=10, beats=4)
def envelope_hats (p: subsequence.PatternBuilder) -> None:

	"""Stack a scalar knob (0.6) with a per-step envelope for hats."""

	profile = su.warp_stack(BASE_LIST, [0.6, ENVELOPE])
	steps = su.density_to_steps(profile, p.rng)
	if steps:
		p.sequence(steps=steps, pitches=42, velocities=(58, 76))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
