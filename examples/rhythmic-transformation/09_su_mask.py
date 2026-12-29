"""Example 09 - su.mask selective retention by parallel mask or steps.

Showcases ``subsequence.sequence_utils.mask()`` filtering a 16-step velocity
list by a cycling binary mask (``against=``), explicit indices (``steps=``),
and a non-zero ghost floor (``zero=25``) across four sections - paired with
voice-led harmony and bass.

Renders 16 bars to ``09_su_mask.mid``.
"""

import pathlib

import subsequence
from subsequence import sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

DRUM_CHANNEL = 10
DRUM_MAP = {"kick": 36, "closed_hat": 42}
BASE_VELOCITIES = [96, 80, 88, 76] * 4
AGAINST_MASK = [1, 0, 0, 1]
EXPLICIT_STEPS = [0, 3, 4, 7, 8, 11, 12, 15]
SEED = 42

composition = subsequence.Composition(bpm=118, key="C", scale="minor", seed=SEED)
composition.harmony(progression=["Cm7", "Abmaj7", "Ebmaj7", "Bb7"], cycle_beats=4)
composition.form([
	subsequence.Section("unmasked", bars=4, energy=0.55),
	subsequence.Section("by_mask", bars=4, energy=0.70),
	subsequence.Section("by_steps", bars=4, energy=0.78),
	subsequence.Section("ghosted", bars=4, energy=0.90),
], loop=True)


@composition.pattern(channel=1, beats=4)
def chords (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Voice-led chords framing the masked hi-hat groove."""

	energy = p.section.energy if p.section else 0.6
	low = int(52 + energy * 14)
	p.chord(chord, root=60, beat=0.0, duration=3.6, velocity=(low, low + 14), inversion=p.cycle % 2)


@composition.pattern(channel=2, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Warm bass root anchoring the four-on-the-floor kick."""

	root = chord.bass_note(48)
	p.note(root, beat=0.0, duration=1.5, velocity=(82, 96))
	p.note(root, beat=2.0, duration=1.5, velocity=(76, 90))


@composition.pattern(channel=DRUM_CHANNEL, beats=4, drum_note_map=DRUM_MAP)
def masked_drums (p: subsequence.PatternBuilder) -> None:

	"""Filter 16-step hi-hat velocities via su.mask across sections."""

	name = p.section.name if p.section else "unmasked"

	if name == "unmasked":
		vels = BASE_VELOCITIES
	elif name == "by_mask":
		vels = su.mask(BASE_VELOCITIES, against=AGAINST_MASK)
	elif name == "by_steps":
		vels = su.mask(BASE_VELOCITIES, steps=EXPLICIT_STEPS)
	else:
		vels = su.mask(BASE_VELOCITIES, against=AGAINST_MASK, zero=28)

	p.hit_steps("kick", [0, 4, 8, 12], velocity=(84, 96), duration=0.25, grid=16)
	for step, vel in enumerate(vels):
		if vel > 0:
			p.hit_steps("closed_hat", [step], velocity=vel, duration=0.125, grid=16)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
