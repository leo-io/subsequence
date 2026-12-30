"""Didactic example 04 - su.rhythmic_evenness geometric onset spread.

Demonstrates ``subsequence.sequence_utils.rhythmic_evenness(onsets, grid,
normalize)`` contrasting maximally even ``[0, 4, 8, 12]`` against clustered
``[0, 1, 2, 3]`` over C-major harmony and bass.

Renders 8 bars to ``04_su_rhythmic_evenness.mid``.
"""

import pathlib

import subsequence
from subsequence import sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

GRID = 16
EVEN = [0, 4, 8, 12]
CLUSTERED = [0, 1, 2, 3]
EVEN_SCORE = su.rhythmic_evenness(EVEN, GRID, normalize=True)
CLUSTER_SCORE = su.rhythmic_evenness(CLUSTERED, GRID, normalize=True)

composition = subsequence.Composition(bpm=112, key="C", scale="major", seed=42)
composition.harmony(style="diatonic_major", cycle_beats=4, key_pull=0.35)


@composition.pattern(channel=1, beats=4)
def even_part (p, chord):

	"""Play maximally even [0, 4, 8, 12] scaled by its evenness score."""

	if p.cycle < 4 or p.cycle >= 6:
		tones = chord.tones(root=60, count=4)
		vel = round(68 + EVEN_SCORE * 28)
		p.sequence(EVEN, tones, grid=GRID, velocity=(vel - 5, vel + 5), durations=0.35)


@composition.pattern(channel=2, beats=4)
def clustered_part (p, chord):

	"""Play clustered [0, 1, 2, 3] for side-by-side comparison."""

	if 2 <= p.cycle < 6:
		tones = chord.tones(root=72, count=4)
		vel = round(68 + CLUSTER_SCORE * 28)
		p.sequence(CLUSTERED, tones, grid=GRID, velocity=(vel - 5, vel + 5), durations=0.22)


@composition.pattern(channel=3, beats=4)
def bass (p, chord):

	"""Anchor each bar with chord.bass_note()."""

	p.repeat(chord.bass_note(48, octave_offset=-1), spacing=1.0, velocity=(76, 88), duration=0.55)


if __name__ == "__main__":

	composition.render(bars=8, filename=OUTPUT_MIDI, split_channels=False)
