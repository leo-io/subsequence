"""Didactic example 04 - su.combine_densities multi-layer consensus.

Demonstrates ``subsequence.sequence_utils.combine_densities(layers,
strategy)`` rotating through ``"geomean"``, ``"min"``, ``"mean"``, and
``"product"`` over A-minor harmony, bass, and a quarter-note pulse.

Renders 16 bars to ``04_su_combine_densities.mid``.
"""

import pathlib

import subsequence

su = subsequence.sequence_utils

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LAYERS = [0.8, [0.9, 0.5, 0.1, 0.0], [0.6, 0.6, 0.6, 0.6]]
STRATEGIES = ["geomean", "min", "mean", "product"]
RESULTS = {name: su.combine_densities(LAYERS, strategy=name) * 4 for name in STRATEGIES}

composition = subsequence.Composition(bpm=120, key="A", scale="minor", seed=42)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)


@composition.pattern(channel=1, beats=4)
def combined_part (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Rotate through geomean, min, mean, and product consensus profiles."""

	consensus = RESULTS[STRATEGIES[p.cycle % len(STRATEGIES)]]
	steps = su.density_to_steps(consensus, p.rng)
	tones = chord.tones(root=69, count=4)
	if steps:
		p.sequence(
			steps=steps,
			pitches=[tones[i % len(tones)] for i in range(len(steps))],
			velocities=[56 + round(consensus[i] * 48) for i in steps],
			durations=0.22,
		)


@composition.pattern(channel=2, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


@composition.pattern(channel=10, beats=4)
def pulse_reference (p: subsequence.PatternBuilder) -> None:

	"""Quarter-note pulse framing the zero-step gaps."""

	p.sequence(steps=[0, 4, 8, 12], pitches=36, velocities=(82, 94))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
