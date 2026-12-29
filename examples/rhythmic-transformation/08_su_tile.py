"""Example 08 - su.tile cyclic sequence repetition and truncation.

Showcases ``subsequence.sequence_utils.tile()`` repeating a 3-step accent
cell ``[100, 70, 50]`` to exact target lengths (2, 6, 8, and 16) across four
sections, driving closed hi-hat dynamics over voice-led harmony and bass.

Renders 16 bars to ``08_su_tile.mid``.
"""

import pathlib

import subsequence
from subsequence import sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

DRUM_CHANNEL = 10
DRUM_MAP = {"kick": 36, "closed_hat": 42}
CELL = [100, 70, 50]
SEED = 42

composition = subsequence.Composition(bpm=120, key="C", scale="minor", seed=SEED)
composition.harmony(progression=["Cm7", "Fm7", "Abmaj7", "Bb7"], cycle_beats=4)
composition.form([
	subsequence.Section("len2", bars=4, energy=0.45),
	subsequence.Section("len6", bars=4, energy=0.62),
	subsequence.Section("len8", bars=4, energy=0.76),
	subsequence.Section("len16", bars=4, energy=0.90),
], loop=True)


@composition.pattern(channel=1, beats=4)
def chords (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Voice-led chords gliding above the polymetric 3-over-16 accents."""

	energy = p.section.energy if p.section else 0.6
	low = int(52 + energy * 14)
	p.chord(chord, root=60, beat=0.0, duration=3.6, velocity=(low, low + 14), inversion=p.cycle % 2)


@composition.pattern(channel=2, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Quarter-note bass pulse keeping the 4/4 grid clear."""

	root = chord.bass_note(48)
	p.hit(root, [0.0, 2.0], duration=1.4, velocity=(82, 96))


@composition.pattern(channel=DRUM_CHANNEL, beats=4, drum_note_map=DRUM_MAP)
def tiled_drums (p: subsequence.PatternBuilder) -> None:

	"""Tile a 3-step velocity cell to varying lengths across sections."""

	lengths = {"len2": 2, "len6": 6, "len8": 8, "len16": 16}
	name = p.section.name if p.section else "len16"
	vels = su.tile(CELL, lengths[name])

	for step, vel in enumerate(vels):
		p.hit_steps("closed_hat", [step], velocity=vel, duration=0.125, grid=16)

	p.hit_steps("kick", [0, 4, 8, 12], velocity=(82, 94), duration=0.25, grid=16)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
