"""Didactic example 04 - p.duck_map sidechain velocity multipliers.

Demonstrates ``PatternBuilder.duck_map(steps, floor, grid)`` publishing full
(``floor=0.0``) and partial (``floor=0.35``) sidechain duck maps from a kick
pattern into ``p.data`` for bass and chord voices to consume.

Renders 16 bars to ``04_p_duck_map.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CH_KICK = 10
CH_BASS = 1
CH_PAD = 2

KICK_STEPS = [0, 4, 8, 12]

composition = subsequence.Composition(bpm=124, key="A", scale="minor", seed=42)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)
composition.data["duck"] = [1.0] * 16
composition.data["duck_partial"] = [1.0] * 16


@composition.pattern(channel=CH_KICK, beats=4)
def kick (p: subsequence.PatternBuilder) -> None:

	"""Play four-on-the-floor kick and publish full/partial duck maps."""

	p.sequence(steps=KICK_STEPS, pitches=36, durations=0.25, velocities=(100, 112))
	p.data["duck"] = p.duck_map(KICK_STEPS, floor=0.0, grid=16)
	p.data["duck_partial"] = p.duck_map(KICK_STEPS, floor=0.35, grid=16)


@composition.pattern(channel=CH_BASS, beats=4)
def ducked_bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Apply full sidechain ducking (floor=0.0) on chord.bass_note()."""

	p.sequence(steps=list(range(16)), pitches=chord.bass_note(48, octave_offset=-1), durations=0.2, velocities=96)
	p.scale_velocities(p.data["duck"], grid=16)


@composition.pattern(channel=CH_PAD, beats=4)
def pumped_pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Apply partial sidechain pumping (floor=0.35) across chord tones."""

	p.sequence(steps=list(range(16)), pitches=chord.tones(root=60, count=4) * 4, durations=0.2, velocities=86)
	p.scale_velocities(p.data["duck_partial"], grid=16)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
