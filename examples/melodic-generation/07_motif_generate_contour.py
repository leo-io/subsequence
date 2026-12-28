"""Didactic example 07 - Motif.generate soft contour bias and isolated walk dials.

Focuses exclusively on ``Motif.generate()`` contour envelopes and standalone
scoring dials (active when ``state=None``), isolating one variable at a time:

- ``contour`` is a **soft scoring multiplier** (``contour_factor`` applies a
  cubic falloff ``max(0.04, (1 - |height - target|) ** 3)``), NOT a hard
  monotonic constraint. Local steps, post-leap reversals, diversity penalties,
  and random draws still compete with the envelope:
  - ``None``: No target-height envelope (``contour_factor == 1.0``).
  - ``"ascending"``: Target height rises linearly from ``0.10`` to ``0.95``.
  - ``"arch"``: Target height follows ``0.15 + 0.80 * sin(pi * pos)``.
  - ``"descending"``: Target height falls linearly from ``0.95`` to ``0.10``.
  - ``"valley"``: Target height follows ``0.95 - 0.80 * sin(pi * pos)``.
  All five motifs on Channel 1 share the **exact same** ``rhythm``, ``scale``,
  ``seed``, ``nir_strength``, ``pitch_diversity``, and ``tessitura_strength``
  so every pitch difference comes strictly from ``contour=``.
- Standalone walk dials on Channel 2 hold ``rhythm``, ``scale``,
  ``contour=None`` (``contour_factor == 1.0``, so the 25:1 cubic contour
  envelope does not mask the milder ``1.0..2.3x`` NIR and ``1.0..1.6x``
  tessitura multipliers), and ``seed`` constant against a neutral dial baseline
  (``nir_strength=0.0``, ``pitch_diversity=1.0``, ``tessitura_strength=0.0``),
  activating one dial per bar:
  1. Neutral baseline (only ``range_gravity_factor`` active).
  2. ``nir_strength=1.0`` only.
  3. ``pitch_diversity=0.05`` only.
  4. ``tessitura_strength=1.0`` only.

Renders 20 bars (four complete 5-bar contour cycles and five 4-bar dial cycles)
to ``07_motif_generate_contour.mid``.
"""

import pathlib
import typing

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CONTOUR_ABLATION_CHANNEL = 1
DIAL_ABLATION_CHANNEL = 2

composition = subsequence.Composition(bpm=118, key="E", scale="dorian", seed=33)

EIGHT_NOTE_GRID = [0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5]
CONTOUR_SEED = 19


def make_contour_variant (contour_name: typing.Optional[str]) -> subsequence.Motif:

	"""Build one motif with identical seed and dials, varying only contour=."""

	return subsequence.Motif.generate(
		rhythm=EIGHT_NOTE_GRID,
		scale="dorian",
		contour=contour_name,
		nir_strength=0.5,
		pitch_diversity=0.6,
		tessitura_strength=0.3,
		velocities=86,
		durations=0.4,
		seed=CONTOUR_SEED,
	)


# 1. Controlled contour comparison: identical seed and dials, only contour changes.
unshaped_motif = make_contour_variant(None)
ascending_motif = make_contour_variant("ascending")
arch_motif = make_contour_variant("arch")
descending_motif = make_contour_variant("descending")
valley_motif = make_contour_variant("valley")

contour_comparison_phrase = (
	unshaped_motif
	+ ascending_motif
	+ arch_motif
	+ descending_motif
	+ valley_motif
)

# 2. Controlled standalone-dial ablation: identical seed, rhythm, and contour=None,
#    turning on exactly one dial at a time from the neutral baseline.
DIAL_RHYTHM = [0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5]
DIAL_SEED = 4

unshaped_neutral_dials = subsequence.Motif.generate(
	rhythm=DIAL_RHYTHM,
	scale="dorian",
	contour=None,
	nir_strength=0.0,
	pitch_diversity=1.0,
	tessitura_strength=0.0,
	velocities=78,
	durations=0.42,
	seed=DIAL_SEED,
)

unshaped_nir_only = subsequence.Motif.generate(
	rhythm=DIAL_RHYTHM,
	scale="dorian",
	contour=None,
	nir_strength=1.0,
	pitch_diversity=1.0,
	tessitura_strength=0.0,
	velocities=78,
	durations=0.42,
	seed=DIAL_SEED,
)

unshaped_diversity_only = subsequence.Motif.generate(
	rhythm=DIAL_RHYTHM,
	scale="dorian",
	contour=None,
	nir_strength=0.0,
	pitch_diversity=0.05,
	tessitura_strength=0.0,
	velocities=78,
	durations=0.42,
	seed=DIAL_SEED,
)

unshaped_tessitura_only = subsequence.Motif.generate(
	rhythm=DIAL_RHYTHM,
	scale="dorian",
	contour=None,
	nir_strength=0.0,
	pitch_diversity=1.0,
	tessitura_strength=1.0,
	velocities=78,
	durations=0.42,
	seed=DIAL_SEED,
)

dial_ablation_phrase = (
	unshaped_neutral_dials
	+ unshaped_nir_only
	+ unshaped_diversity_only
	+ unshaped_tessitura_only
)


@composition.pattern(channel=CONTOUR_ABLATION_CHANNEL, beats=4)
def contour_ablation_lead (p: subsequence.PatternBuilder) -> None:

	"""Cycle None -> ascending -> arch -> descending -> valley with identical seed/dials."""

	p.phrase(contour_comparison_phrase, root=64, fit=0.0)


@composition.pattern(channel=DIAL_ABLATION_CHANNEL, beats=4)
def dial_ablation_counterline (p: subsequence.PatternBuilder) -> None:

	"""Cycle neutral -> +nir_strength -> +pitch_diversity -> +tessitura_strength."""

	p.phrase(dial_ablation_phrase, root=52, fit=0.0)


if __name__ == "__main__":

	composition.render(bars=20, filename=OUTPUT_MIDI, split_channels=False)
