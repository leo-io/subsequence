"""Didactic example 07 - Motif.generate soft contour bias and walk dials.

Demonstrates ``Motif.generate()`` contour envelopes (``None``,
``"ascending"``, ``"arch"``, ``"descending"``, ``"valley"``) over an E-dorian
harmony and bass anchor, paired with a companion line isolating standalone
walk dials (``nir_strength``, ``pitch_diversity``, ``tessitura_strength``).

Renders 20 bars to ``07_motif_generate_contour.mid``.
"""

import pathlib
import typing

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CONTOUR_CHANNEL = 1
DIAL_CHANNEL = 2
BASS_CHANNEL = 3

composition = subsequence.Composition(bpm=118, key="E", scale="dorian", seed=33)
composition.harmony(style="dorian_minor", cycle_beats=4, key_pull=0.3)

GRID = [0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5]


def _contour_motif (contour_name: typing.Optional[str]) -> subsequence.Motif:

	"""Build one E-dorian motif varying only contour=."""

	return subsequence.Motif.generate(
		rhythm=GRID,
		scale="dorian",
		contour=contour_name,
		nir_strength=0.5,
		pitch_diversity=0.6,
		tessitura_strength=0.3,
		velocities=(72, 92),
		durations=0.4,
		seed=19,
	)


CONTOUR_PHRASE = (
	_contour_motif(None)
	+ _contour_motif("ascending")
	+ _contour_motif("arch")
	+ _contour_motif("descending")
	+ _contour_motif("valley")
)

DIAL_PHRASE = (
	subsequence.Motif.generate(rhythm=GRID, scale="dorian", contour=None, nir_strength=0.0, pitch_diversity=1.0, tessitura_strength=0.0, velocities=(64, 80), durations=0.42, seed=4)
	+ subsequence.Motif.generate(rhythm=GRID, scale="dorian", contour=None, nir_strength=1.0, pitch_diversity=1.0, tessitura_strength=0.0, velocities=(64, 80), durations=0.42, seed=4)
	+ subsequence.Motif.generate(rhythm=GRID, scale="dorian", contour=None, nir_strength=0.0, pitch_diversity=0.05, tessitura_strength=0.0, velocities=(64, 80), durations=0.42, seed=4)
	+ subsequence.Motif.generate(rhythm=GRID, scale="dorian", contour=None, nir_strength=0.0, pitch_diversity=1.0, tessitura_strength=1.0, velocities=(64, 80), durations=0.42, seed=4)
)


@composition.pattern(channel=CONTOUR_CHANNEL, beats=4)
def contour_lead (p: subsequence.PatternBuilder) -> None:

	"""Cycle None, ascending, arch, descending, and valley contours."""

	p.phrase(CONTOUR_PHRASE, root=64, fit=0.0)


@composition.pattern(channel=DIAL_CHANNEL, beats=4)
def dial_counterline (p: subsequence.PatternBuilder) -> None:

	"""Cycle neutral, nir_strength, pitch_diversity, and tessitura_strength."""

	p.phrase(DIAL_PHRASE, root=52, fit=0.0)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=20, filename=OUTPUT_MIDI, split_channels=False)
