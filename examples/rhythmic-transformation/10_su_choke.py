"""Example 10 - su.choke complement suppression (hi-hat vs kick).

Showcases ``subsequence.sequence_utils.choke()`` ducking closed hi-hat hits
wherever the kick fires, comparing ``against=``, ``steps=``, and a soft
residual ``floor=28`` across four sections - paired with voice-led harmony
and bass.

Renders 16 bars to ``10_su_choke.mid``.
"""

import pathlib

import subsequence
from subsequence import sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

DRUM_CHANNEL = 10
DRUM_MAP = {"kick": 36, "closed_hat": 42}
HAT_VELOCITIES = [84] * 16
KICK_STEPS = [0, 4, 8, 10, 12]
KICK_MASK = [1 if i in KICK_STEPS else 0 for i in range(16)]
SEED = 42

composition = subsequence.Composition(bpm=122, key="C", scale="minor", seed=SEED)
composition.harmony(progression=subsequence.Progression.generate(style="aeolian_minor", bars=4, cadence="open", seed=SEED), cycle_beats=4)
composition.form([
	subsequence.Section("open", bars=4, energy=0.55),
	subsequence.Section("choke_mask", bars=4, energy=0.72),
	subsequence.Section("choke_steps", bars=4, energy=0.80),
	subsequence.Section("soft_floor", bars=4, energy=0.90),
], loop=True)


@composition.pattern(channel=1, beats=4, voice_leading=True)
def chords (p, chord):

	"""Voice-led chords riding above the kick-choked hi-hat groove."""

	low = int(52 + p.energy * 14)
	p.broken_chord(chord, root=60, order=[0, 1, 2] if p.energy < 0.65 else [0, 2, 1, 3], spacing=1.0 if p.energy < 0.65 else 0.5, velocity=(low, low + 14), duration=0.85)


@composition.pattern(channel=2, beats=4)
def bass (p, chord):

	"""Bass line locking to the syncopated kick pattern."""

	root = chord.bass_note(48)
	p.hit(root, [0.0, 2.0, 2.5], duration=0.45, velocity=(82, 96))


@composition.pattern(channel=DRUM_CHANNEL, beats=4, drum_note_map=DRUM_MAP)
def choked_drums (p):

	"""Suppress hi-hat hits on kick positions using su.choke."""

	name = p.section.name if p.section else "open"

	if name == "open":
		vels = HAT_VELOCITIES
	elif name == "choke_mask":
		vels = su.choke(HAT_VELOCITIES, against=KICK_MASK)
	elif name == "choke_steps":
		vels = su.choke(HAT_VELOCITIES, steps=KICK_STEPS)
	else:
		vels = su.choke(HAT_VELOCITIES, against=KICK_MASK, floor=28)

	p.hit_steps("kick", KICK_STEPS, velocity=(94, 108), duration=0.25, grid=16)
	for step, vel in enumerate(vels):
		if vel > 0:
			p.hit_steps("closed_hat", [step], velocity=vel, duration=0.125, grid=16)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
