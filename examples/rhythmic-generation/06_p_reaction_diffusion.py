"""Example 06 - p.reaction_diffusion 1D Gray-Scott rhythm simulation.

Showcases ``PatternBuilder.reaction_diffusion()`` on a ring of 16 cells across
four sections, isolating ``feed_rate``, ``kill_rate``, ``threshold``, and
simulation ``steps`` - paired with voice-led minor harmony and bass.

Renders 16 bars to ``06_p_reaction_diffusion.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

KICK = 36
SNARE = 38
HAT = 42
SEED = 42

composition = subsequence.Composition(bpm=120, key="C", scale="minor", seed=SEED)
composition.harmony(progression=["Cm7", "Fm7", "Abmaj7", "Bb7"], cycle_beats=4)
composition.form([
	subsequence.Section("feed", bars=4, energy=0.50),
	subsequence.Section("kill", bars=4, energy=0.65),
	subsequence.Section("threshold", bars=4, energy=0.80),
	subsequence.Section("steps", bars=4, energy=0.90),
], loop=True)


@composition.pattern(channel=1, beats=4)
def chords (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Voice-led chords framing the organic Gray-Scott rhythms."""

	energy = p.section.energy if p.section else 0.6
	low = int(52 + energy * 14)
	p.chord(chord, root=60, beat=0.0, duration=3.7, velocity=(low, low + 14), inversion=p.cycle % 2)


@composition.pattern(channel=2, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Low pedal bass supporting each bar."""

	root = chord.bass_note(48)
	p.note(root, beat=0.0, duration=1.5, velocity=(84, 98))
	p.note(root, beat=2.0, duration=1.2, velocity=(74, 88))


@composition.pattern(channel=10, beats=4)
def rd_drums (p: subsequence.PatternBuilder) -> None:

	"""Isolate feed_rate, kill_rate, threshold, and steps across sections."""

	name = p.section.name if p.section else "feed"

	if name == "feed":
		p.reaction_diffusion(KICK, threshold=0.35, velocity=(92, 106), duration=0.12, feed_rate=0.078, kill_rate=0.061, steps=1000)
		p.reaction_diffusion(HAT, threshold=0.25, velocity=(56, 72), duration=0.08, feed_rate=0.082, kill_rate=0.061, steps=1000)

	elif name == "kill":
		p.reaction_diffusion(KICK, threshold=0.35, velocity=(92, 106), duration=0.12, feed_rate=0.08, kill_rate=0.060, steps=1000)
		p.reaction_diffusion(SNARE, threshold=0.45, velocity=(78, 92), duration=0.1, feed_rate=0.08, kill_rate=0.062, steps=1000)

	elif name == "threshold":
		p.reaction_diffusion(KICK, threshold=0.25, velocity=(90, 104), duration=0.12, feed_rate=0.08, kill_rate=0.061, steps=1000)
		p.reaction_diffusion(SNARE, threshold=0.55, velocity=(82, 96), duration=0.1, feed_rate=0.08, kill_rate=0.061, steps=1000)

	else:
		p.reaction_diffusion(KICK, threshold=0.35, velocity=(92, 106), duration=0.12, feed_rate=0.08, kill_rate=0.061, steps=200)
		p.reaction_diffusion(HAT, threshold=0.35, velocity=(58, 76), duration=0.08, feed_rate=0.08, kill_rate=0.061, steps=1500)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
