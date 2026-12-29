"""Guide example 06 - adaptive bass driven by live drum syncopation analysis.

Registers the drum pattern first, reads ``p.placed()`` before applying groove,
converts note positions to sixteenth-note grid steps, and stores the
``sequence_utils.syncopation()`` score in ``p.data``. The bass pattern reads
that score and drops to a sparse two-note anchor whenever syncopation exceeds
0.5.

Run: ``uv run python examples/rhythmic-analysis/06_adaptive_bass.py``
Inputs: none.
Expected output: renders 8 bars to ``06_adaptive_bass.mid`` alternating
between low-syncopation bars (driving bass) and high-syncopation bars (sparse
bass).
"""

import pathlib
import typing

import subsequence
import subsequence.constants.instruments.gm_drums as gm_drums
from subsequence import sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))
GRID = 16
SYNCOPATION_LOG: typing.List[float] = []
SWING_GROOVE = subsequence.Groove.swing(percent=57)

STRAIGHT_STEPS = [0, 4, 8, 12]
SYNCOPATED_STEPS = [1, 3, 6, 9, 11, 14]

composition = subsequence.Composition(bpm=118, key="E", scale="minor", seed=42)
composition.harmony(progression=["Em7", "Cmaj7", "Am7", "B7"], cycle_beats=8)


@composition.pattern(channel=10, beats=4, drum_note_map=gm_drums.GM_DRUM_MAP)
def drums (p: subsequence.PatternBuilder) -> None:

	"""Alternate straight and heavily syncopated bars, storing the pre-groove score."""

	steps = STRAIGHT_STEPS if (p.cycle // 2) % 2 == 0 else SYNCOPATED_STEPS
	p.hit_steps("kick_1", steps, grid=GRID, velocity=(90, 104), duration=0.2)
	p.hit_steps("snare_1", [4, 12] if (p.cycle // 2) % 2 == 0 else [3, 11, 14], grid=GRID, velocity=(74, 88), duration=0.12)

	# Measure rhythmic syncopation on the quantised grid before groove shifts timings.
	# PlacedNote.position is expressed in pulses (960 pulses per beat), so one
	# sixteenth-note step in a 4-beat bar is 240 pulses.
	pulses_per_step = (p.bar_beats * 960) / GRID
	grid_steps = sorted({round(note.position / pulses_per_step) % GRID for note in p.placed()})
	score = su.syncopation(grid_steps, GRID)
	p.data["drum_syncopation"] = score
	SYNCOPATION_LOG.append(score)

	p.groove(SWING_GROOVE)


@composition.pattern(channel=2, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Play driving eighth notes on straight bars and a sparse anchor on busy bars."""

	score = float(p.data.get("drum_syncopation", 0.0))
	root = chord.bass_note(40)
	fifth = root + 7

	if score > 0.5:
		p.note(root, beat=0.0, velocity=(82, 92), duration=1.5)
		p.note(fifth, beat=2.0, velocity=(76, 86), duration=1.0)
	else:
		p.sequence(steps=range(0, 16, 2), pitches=[root, root, fifth, root], grid=GRID, velocities=(80, 94), durations=0.35)


if __name__ == "__main__":

	composition.render(bars=8, filename=OUTPUT_MIDI, split_channels=False)
	print(f"Syncopation scores by bar: {[round(s, 3) for s in SYNCOPATION_LOG]}")
