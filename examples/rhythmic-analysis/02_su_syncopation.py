"""Didactic example 02 - su.syncopation metric-weight displacement scoring.

Demonstrates ``subsequence.sequence_utils.syncopation(onsets, grid)``
contrasting on-beat ``[0, 4, 8, 12]`` against displaced ``[1, 5, 9, 13]``
over C-minor harmony, bass, and a light pulse reference.

Renders 8 bars to ``02_su_syncopation.mid``.
"""

import pathlib

import subsequence
from subsequence import sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

GRID = 16
ON_BEAT = [0, 4, 8, 12]
DISPLACED = [1, 5, 9, 13]
SYNC_ON = su.syncopation(ON_BEAT, GRID)
SYNC_DISP = su.syncopation(DISPLACED, GRID)

composition = subsequence.Composition(bpm=116, key="C", scale="minor", seed=42)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)


@composition.pattern(channel=1, beats=4)
def syncopated_chords (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Compare on-beat vs sixteenth-displaced chord hits scaled by syncopation."""

	steps, score = (ON_BEAT, SYNC_ON) if p.cycle < 4 else (DISPLACED, SYNC_DISP)
	vel = round(68 + score * 34)
	for step in steps:
		p.strum(chord, root=60, count=3, beat=step * 0.25, spacing=0.03, direction="low_to_high", velocity=(vel - 6, vel + 6), duration=0.35)


@composition.pattern(channel=2, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor the straight pulse with chord.bass_note()."""

	low = chord.bass_note(48, octave_offset=-1)
	p.hit_steps(low, ON_BEAT, grid=GRID, velocity=(74, 88), duration=0.45)


@composition.pattern(channel=10, beats=4)
def pulse_reference (p: subsequence.PatternBuilder) -> None:

	"""Soft quarter-note click so displacement is clearly heard."""

	p.hit_steps(42, ON_BEAT, grid=GRID, velocity=(50, 62), duration=0.1)


if __name__ == "__main__":

	composition.render(bars=8, filename=OUTPUT_MIDI, split_channels=False)
