"""Guide exercise B - adaptive pitch-bend slides on fast bass notes.

Extends ``rhythmic-analysis/06_adaptive_bass.py`` by adding ``p.slide()`` on
selected fast bass notes whenever the bar's pre-groove syncopation score is
at or below 0.5. Sparse bars omit slides, and pitch bends return to centre.

Run: ``uv run python examples/microtonality-and-pitch-expression/07_adaptive_slides.py``
Inputs: none.
Expected output: renders 8 bars to ``07_adaptive_slides.mid`` with slides on
driving bass bars and clean unbent anchors on busy drum bars.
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

	pulses_per_step = (p.bar_beats * 960) / GRID
	grid_steps = sorted({round(note.position / pulses_per_step) % GRID for note in p.placed()})
	score = su.syncopation(grid_steps, GRID)
	p.data["drum_syncopation"] = score
	SYNCOPATION_LOG.append(score)

	p.groove(SWING_GROOVE)


@composition.pattern(channel=2, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Play sliding eighth notes on straight bars and unbent anchors on busy bars."""

	score = float(p.data.get("drum_syncopation", 0.0))
	root = chord.bass_note(40)
	fifth = root + 7

	if score > 0.5:
		p.note(root, beat=0.0, velocity=(82, 92), duration=1.5)
		p.note(fifth, beat=2.0, velocity=(76, 86), duration=1.0)
	else:
		p.sequence(steps=range(0, 16, 2), pitches=[root, root, root + 2, root], grid=GRID, velocities=(80, 94), durations=0.35)
		p.slide(steps=[4, 12], time=0.18, bend_range=2.0)


if __name__ == "__main__":

	composition.render(bars=8, filename=OUTPUT_MIDI, split_channels=False)
	print(f"Syncopation scores by bar: {[round(s, 3) for s in SYNCOPATION_LOG[:8]]}")
