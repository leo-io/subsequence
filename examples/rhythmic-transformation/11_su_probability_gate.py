"""Example 11 - su.probability_gate stochastic binary filtering.

Showcases ``subsequence.sequence_utils.probability_gate()`` filtering a
binary rhythm with uniform probability floats and a shorter per-step
probability list (where trailing steps stay open at ``1.0``) using ``p.rng`` -
paired with voice-led harmony and bass.

Renders 16 bars to ``11_su_probability_gate.mid``.
"""

import pathlib

import subsequence
from subsequence import sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

DRUM_CHANNEL = 10
DRUM_MAP = {"kick": 36, "closed_hat": 42}
SOURCE = [1, 0, 1, 1, 0, 1, 0, 1, 1, 0, 1, 1, 0, 1, 0, 1]
SHORT_PROBS = [0.15, 0.25, 0.15, 0.25, 0.15, 0.25, 0.15, 0.25]
SEED = 42

composition = subsequence.Composition(bpm=118, key="C", scale="minor", seed=SEED)
composition.harmony(progression=["Cm7", "Abmaj7", "Fm7", "Bb7"], cycle_beats=4)
composition.form([
	subsequence.Section("full", bars=4, energy=0.55),
	subsequence.Section("half_gate", bars=4, energy=0.70),
	subsequence.Section("half_bar_ramp", bars=4, energy=0.82),
	subsequence.Section("sparse_gate", bars=4, energy=0.45),
], loop=True)


@composition.pattern(channel=1, beats=4)
def chords (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Voice-led chords supporting the gated hi-hat texture."""

	energy = p.section.energy if p.section else 0.6
	low = int(52 + energy * 14)
	p.chord(chord, root=60, beat=0.0, duration=3.6, velocity=(low, low + 14), inversion=p.cycle % 2)


@composition.pattern(channel=2, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Steady root bass grounding the stochastic hi-hat pattern."""

	root = chord.bass_note(48)
	p.note(root, beat=0.0, duration=1.5, velocity=(82, 96))
	p.note(root, beat=2.0, duration=1.4, velocity=(74, 88))


@composition.pattern(channel=DRUM_CHANNEL, beats=4, drum_note_map=DRUM_MAP)
def gated_drums (p: subsequence.PatternBuilder) -> None:

	"""Filter a binary hi-hat pattern via su.probability_gate."""

	name = p.section.name if p.section else "full"

	if name == "full":
		gated = su.probability_gate(SOURCE, 1.0, p.rng)
	elif name == "half_gate":
		gated = su.probability_gate(SOURCE, 0.55, p.rng)
	elif name == "half_bar_ramp":
		gated = su.probability_gate(SOURCE, SHORT_PROBS, p.rng)
	else:
		gated = su.probability_gate(SOURCE, 0.30, p.rng)

	p.hit_steps("kick", [0, 4, 8, 12], velocity=(84, 96), duration=0.25, grid=16)
	p.hit_steps("closed_hat", su.sequence_to_indices(gated), velocity=(78, 96), duration=0.125, grid=16)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
