"""Didactic example 04 - su.combine_densities metric and section blending.

Demonstrates ``subsequence.sequence_utils.combine_densities(layers, strategy)``
blending a 16-step metric accent curve (from ``su.build_metric_weights``) with
a section-dependent activity curve, then capping each probability at 0.85.

``"geomean"`` is chosen here because it balances both layers smoothly while
allowing near-zero rests in the activity curve to keep steps quiet.  Swap
``STRATEGY`` to:
- ``"min"`` for a strict gate where the lowest layer wins,
- ``"mean"`` for a forgiving blend that fills weak beats more readily, or
- ``"product"`` for rapid sparsening when layering multiple curves.

Run: ``uv run python examples/rhythmic-density/04_su_combine_densities.py``
Inputs: none.
Expected output: renders 12 bars (verse, chorus, break) to
``04_su_combine_densities.mid``.
"""

import pathlib
import typing

import subsequence

su = subsequence.sequence_utils

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

GRID = 16
STRATEGY = "geomean"
GLOBAL_CEILING = 0.85

# Per-step metric weights in [0, 1] for 4/4 on a 16-step grid.
METRIC_ACCENT = su.build_metric_weights((4, 4), GRID)

# Per-step activity curves in [0, 1] shaped for each section.
SECTION_ACTIVITY: typing.Dict[str, typing.List[float]] = {
	"verse": [0.9, 0.0, 0.3, 0.0, 0.8, 0.0, 0.4, 0.1, 0.9, 0.0, 0.3, 0.0, 0.8, 0.1, 0.4, 0.0],
	"chorus": [1.0, 0.3, 0.6, 0.3, 0.9, 0.3, 0.7, 0.4, 1.0, 0.3, 0.6, 0.4, 0.9, 0.4, 0.7, 0.5],
	"break": [0.8, 0.0, 0.0, 0.0, 0.5, 0.0, 0.0, 0.0, 0.7, 0.0, 0.2, 0.0, 0.0, 0.0, 0.3, 0.0],
}

COMBINED_BY_SECTION: typing.Dict[str, typing.List[float]] = {
	name: [
		min(GLOBAL_CEILING, probability)
		for probability in su.combine_densities([METRIC_ACCENT, activity], strategy=STRATEGY)
	]
	for name, activity in SECTION_ACTIVITY.items()
}

composition = subsequence.Composition(bpm=120, key="A", scale="minor", seed=42)
composition.form([
	subsequence.Section("verse", bars=4),
	subsequence.Section("chorus", bars=4),
	subsequence.Section("break", bars=4),
], loop=True)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)


@composition.pattern(channel=1, beats=4)
def combined_part (p, chord):

	"""Sample actual hits from the section's combined density curve."""

	sec_name = p.section.name if p.section is not None else "verse"
	consensus = COMBINED_BY_SECTION[sec_name]
	steps = su.density_to_steps(consensus, p.rng)
	tones = chord.tones(root=69, count=4)
	if steps:
		p.sequence(
			steps=steps,
			pitches=[tones[i % len(tones)] for i in range(len(steps))],
			grid=GRID,
			velocities=[52 + round(consensus[step] * 56) for step in steps],
			durations=0.22,
		)


@composition.pattern(channel=2, beats=4)
def bass (p, chord):

	"""Anchor each bar with chord.bass_note()."""

	p.arpeggio(chord, root=36, count=3, spacing=1.0, duration=0.65, velocity=(78, 90), direction="low_to_high")


@composition.pattern(channel=10, beats=4)
def pulse_reference (p):

	"""Quarter-note pulse framing the sparse break and busy chorus."""

	p.sequence(steps=[0, 4, 8, 12], pitches=36, grid=GRID, velocities=(82, 94))


if __name__ == "__main__":

	composition.render(bars=12, filename=OUTPUT_MIDI, split_channels=False)
