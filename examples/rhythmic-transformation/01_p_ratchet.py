"""Example 01 - p.ratchet note subdivision and roll dynamics.

Showcases ``PatternBuilder.ratchet()`` subdividing snare hits across four
sections, contrasting subdivision counts, step masks, trigger probability,
crescendo/decrescendo velocity multipliers, easing shapes, and gate lengths -
paired with voice-led minor harmony and bass.

Renders 16 bars to ``01_p_ratchet.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

DRUM_CHANNEL = 10
DRUM_MAP = {"kick": 36, "snare": 38, "closed_hat": 42}
SEED = 42

composition = subsequence.Composition(bpm=112, key="C", scale="minor", seed=SEED)
composition.harmony(progression=["Cm7", "Abmaj7", "Fm7", "G7"], cycle_beats=4)
composition.form([
	subsequence.Section("subdivide", bars=4, energy=0.55),
	subsequence.Section("masked", bars=4, energy=0.70),
	subsequence.Section("swells", bars=4, energy=0.82),
	subsequence.Section("gates", bars=4, energy=0.92),
], loop=True)


@composition.pattern(channel=1, beats=4)
def chords (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Voice-led harmonic bed supporting the ratcheted snare rolls."""

	energy = p.section.energy if p.section else 0.6
	low = int(52 + energy * 14)
	p.chord(chord, root=60, beat=0.0, duration=3.6, velocity=(low, low + 14), inversion=p.cycle % 2)


@composition.pattern(channel=2, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Syncopated bass root anchoring the snare rolls."""

	root = chord.bass_note(48)
	p.note(root, beat=0.0, duration=1.4, velocity=(84, 98))
	p.note(root, beat=2.0, duration=1.4, velocity=(78, 92))


@composition.pattern(channel=DRUM_CHANNEL, beats=4, drum_note_map=DRUM_MAP)
def ratchet_drums (p: subsequence.PatternBuilder) -> None:

	"""Apply p.ratchet to snare hits across formal sections."""

	p.hit_steps("kick", [0, 8], velocity=(96, 108), duration=0.5, grid=16)
	p.hit_steps("snare", [4, 10, 12, 14], velocity=(86, 98), duration=0.5, grid=16)
	p.hit_steps("closed_hat", [0, 2, 4, 6, 8, 10, 12, 14], velocity=(60, 76), duration=0.25, grid=16)

	name = p.section.name if p.section else "subdivide"

	if name == "subdivide":
		subs = 2 if p.cycle % 2 == 0 else 4
		p.ratchet(subdivisions=subs, pitch="snare", gate=0.5)

	elif name == "masked":
		p.ratchet(subdivisions=4, pitch="snare", steps=[4, 12], grid=16, probability=0.75, gate=0.5)

	elif name == "swells":
		if p.cycle % 2 == 0:
			p.ratchet(
				subdivisions=4, pitch="snare", steps=[4, 12], grid=16,
				velocity_start=0.4, velocity_end=1.3, shape="linear",
			)
		else:
			p.ratchet(
				subdivisions=4, pitch="snare", steps=[4, 12], grid=16,
				velocity_start=1.3, velocity_end=0.4, shape="exponential",
			)

	else:
		gate = 0.25 if p.cycle % 2 == 0 else 0.9
		p.ratchet(subdivisions=4, pitch="snare", steps=[4, 12], grid=16, gate=gate)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
