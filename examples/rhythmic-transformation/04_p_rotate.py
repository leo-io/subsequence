"""Example 04 - p.rotate cyclic metric displacement.

Showcases ``PatternBuilder.rotate()`` shifting an asymmetric rimshot figure
later (positive steps) and earlier (negative steps) with wraparound across
four sections, returning to the original phase via a full 16-step turn -
paired with voice-led harmony and bass.

Renders 16 bars to ``04_p_rotate.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

DRUM_CHANNEL = 10
DRUM_MAP = {"rimshot": 37, "kick": 36}
SOURCE_STEPS = [0, 3, 14, 15]
SEED = 42

composition = subsequence.Composition(bpm=116, key="C", scale="minor", seed=SEED)
composition.harmony(progression=["Cm7", "Fm7", "Abmaj7", "Bb7"], cycle_beats=4)
composition.form([
	subsequence.Section("origin", bars=4, energy=0.50),
	subsequence.Section("forward", bars=4, energy=0.68),
	subsequence.Section("backward", bars=4, energy=0.80),
	subsequence.Section("full_turn", bars=4, energy=0.60),
], loop=True)


@composition.pattern(channel=1, beats=4)
def chords (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Voice-led chords framing the shifting rimshot accent."""

	energy = p.section.energy if p.section else 0.6
	low = int(52 + energy * 14)
	p.chord(chord, root=60, beat=0.0, duration=3.6, velocity=(low, low + 14), inversion=p.cycle % 2)


@composition.pattern(channel=2, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Steady half-note bass keeping the downbeat clear during rotation."""

	root = chord.bass_note(48)
	p.note(root, beat=0.0, duration=1.5, velocity=(84, 98))
	p.note(root, beat=2.0, duration=1.2, velocity=(76, 90))


@composition.pattern(channel=DRUM_CHANNEL, beats=4, drum_note_map=DRUM_MAP)
def rotated_rim (p: subsequence.PatternBuilder) -> None:

	"""Rotate the asymmetric rimshot pattern forward, backward, and full turn."""

	p.hit_steps("rimshot", SOURCE_STEPS, velocity=(88, 104), duration=0.125, grid=16)
	name = p.section.name if p.section else "origin"

	if name == "forward":
		p.rotate(steps=1, grid=16)
	elif name == "backward":
		p.rotate(steps=-1, grid=16)
	elif name == "full_turn":
		p.rotate(steps=16, grid=16)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
