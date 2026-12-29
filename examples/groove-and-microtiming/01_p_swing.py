"""Didactic example 01 - p.swing and Groove.swing timing offsets.

Demonstrates ``PatternBuilder.swing(percent, grid, strength)`` stepping
through straight (50%), moderate shuffle (57%), and triplet feel (67%) on
sixteenth- and eighth-note grids, paired with C-major harmony and bass.

Renders 16 bars to ``01_p_swing.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

DRUM_CHANNEL = 10
CHORD_CHANNEL = 1
BASS_CHANNEL = 2

SWING_TABLE = (
	(50.0, 0.25, 0.5),
	(50.0, 0.25, 1.0),
	(57.0, 0.25, 0.5),
	(57.0, 0.25, 1.0),
	(67.0, 0.25, 0.5),
	(67.0, 0.25, 1.0),
	(50.0, 0.5, 0.5),
	(50.0, 0.5, 1.0),
	(57.0, 0.5, 0.5),
	(57.0, 0.5, 1.0),
	(67.0, 0.5, 0.5),
	(67.0, 0.5, 1.0),
	(57.0, 0.25, 1.0),
	(67.0, 0.25, 1.0),
	(57.0, 0.5, 1.0),
	(67.0, 0.5, 1.0),
)

composition = subsequence.Composition(bpm=116, key="C", scale="major", seed=42)
composition.harmony(progression=["Cmaj7", "Am7", "Fmaj7", "G7"], cycle_beats=4)


@composition.pattern(channel=DRUM_CHANNEL, beats=4)
def swung_hats (p: subsequence.PatternBuilder) -> None:

	"""Compare percent 50/57/67 at strength 0.5/1.0 across 16th and 8th grids."""

	percent, grid, strength = SWING_TABLE[p.cycle % len(SWING_TABLE)]
	steps = range(16) if grid == 0.25 else range(0, 16, 2)
	p.hit_steps(36, [0, 8], velocity=(88, 100))
	p.hit_steps(42, steps, velocity=(64, 82))
	p.swing(percent=percent, grid=grid, strength=strength)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Swing gentle chord stabs along with the drum groove."""

	percent, grid, strength = SWING_TABLE[p.cycle % len(SWING_TABLE)]
	p.strum(chord, root=60, count=4, beat=0.0, spacing=0.04, direction="low_to_high", velocity=(56, 70), duration=1.8)
	p.strum(chord, root=60, count=4, beat=2.5, spacing=0.04, direction="low_to_high", velocity=(50, 64), duration=1.2)
	p.swing(percent=percent, grid=grid, strength=strength)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each swung bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=2.8, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
