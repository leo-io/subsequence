"""Example 05 - p.cellular_2d Life-like cellular automata.

Showcases ``PatternBuilder.cellular_2d()`` mapping four CA rows to drum
pitches with per-row velocities, comparing ``initial_state`` modes
(``"random"``, ``"center"``, and an explicit 2D binary grid) and Life-like
rules (``"B368/S245"``, ``"B3/S23"``) alongside voice-led harmony and bass.

Renders 16 bars to ``05_p_cellular_2d.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

PITCHES = [36, 38, 42, 46]
VELOCITIES = [110, 90, 72, 64]
SEED = 42

EXPLICIT_STATE = [
	[0, 0, 1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0],
	[0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1, 0],
	[0, 1, 1, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 1, 0],
	[0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 0, 1, 0],
]

composition = subsequence.Composition(bpm=120, key="C", scale="minor", seed=SEED)
composition.harmony(progression=["Cm7", "Ebmaj7", "Abmaj7", "Bb7"], cycle_beats=4)
composition.form([
	subsequence.Section("sparse_random", bars=4, energy=0.45),
	subsequence.Section("dense_life", bars=4, energy=0.70),
	subsequence.Section("center_seed", bars=4, energy=0.80),
	subsequence.Section("glider_seed", bars=4, energy=0.90),
], loop=True)


@composition.pattern(channel=1, beats=4)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustained voice-led pad balancing the 2D automaton percussion."""

	energy = p.section.energy if p.section else 0.6
	low = int(52 + energy * 14)
	p.chord(chord, root=60, beat=0.0, duration=3.8, velocity=(low, low + 14), inversion=p.cycle % 2)


@composition.pattern(channel=2, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Warm bass anchor tracking chord roots."""

	root = chord.bass_note(48)
	p.note(root, beat=0.0, duration=1.8, velocity=(82, 96))
	p.note(root, beat=2.5, duration=1.0, velocity=(74, 88))


@composition.pattern(channel=10, beats=4)
def ca2d_drums (p: subsequence.PatternBuilder) -> None:

	"""Evolve four percussion rows with p.cellular_2d across sections."""

	name = p.section.name if p.section else "sparse_random"

	if name == "sparse_random":
		p.cellular_2d(
			PITCHES, rule="B368/S245", initial_state="random",
			density=0.25, velocities=VELOCITIES, duration=0.1,
		)

	elif name == "dense_life":
		p.cellular_2d(
			PITCHES, rule="B3/S23", initial_state="random",
			density=0.65, velocities=VELOCITIES, duration=0.1,
		)

	elif name == "center_seed":
		p.cellular_2d(
			PITCHES, rule="B3/S23", initial_state="center",
			velocities=VELOCITIES, duration=0.1,
		)

	else:
		p.cellular_2d(
			PITCHES, rule="B3/S23", initial_state=EXPLICIT_STATE,
			velocities=VELOCITIES, duration=0.1,
		)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
