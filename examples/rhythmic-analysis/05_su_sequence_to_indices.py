"""Didactic example 05 - su.sequence_to_indices binary-to-onset bridge.

Demonstrates ``subsequence.sequence_utils.sequence_to_indices(sequence)``
converting a binary clave mask and full 16-step grid into 0-based indices
ready for rhythmic analysis and playback over C-minor harmony and bass.

Renders 8 bars to ``05_su_sequence_to_indices.mid``.
"""

import pathlib

import subsequence
from subsequence import sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

GRID = 16
CLAVE_INDICES = su.sequence_to_indices([1, 0, 0, 1, 0, 0, 1, 0, 0, 0, 1, 0, 1, 0, 0, 0])
FULL_INDICES = su.sequence_to_indices([1] * GRID)

composition = subsequence.Composition(bpm=118, key="C", scale="minor", seed=42)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)


@composition.pattern(channel=1, beats=4)
def clave_part (p, chord):

	"""Articulate the clave index list across upper chord tones."""

	tones = chord.tones(root=60, count=4)
	p.sequence(CLAVE_INDICES, tones, grid=GRID, velocity=(78, 96), durations=0.25)


@composition.pattern(channel=2, beats=4)
def bass (p, chord):

	"""Anchor each bar with chord.bass_note()."""

	p.bresenham(chord.bass_note(48, octave_offset=-1), pulses=3, velocity=(80, 92), duration=0.6)


@composition.pattern(channel=10, beats=4)
def full_grid_part (p):

	"""Add a quiet full 16-step hat texture during the second half."""

	if p.cycle >= 4:
		p.hit_steps(42, FULL_INDICES, grid=GRID, velocity=(44, 58), duration=0.1)


if __name__ == "__main__":

	composition.render(bars=8, filename=OUTPUT_MIDI, split_channels=False)
