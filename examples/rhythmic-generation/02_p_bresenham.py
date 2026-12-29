"""Example 02 - p.bresenham line-drawing pulse distribution.

Showcases ``PatternBuilder.bresenham()`` across four formal sections,
contrasting pulse counts (3, 5, 8), trigger probability, and
``no_overlap=True`` against preplaced anchors - accompanied by voice-led
harmony and bass.

Renders 16 bars to ``02_p_bresenham.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

KICK = 36
SNARE = 38
HAT = 42
SEED = 42

composition = subsequence.Composition(bpm=118, key="C", scale="minor", seed=SEED)
composition.harmony(progression=["Cm7", "Fm7", "Abmaj7", "G7"], cycle_beats=4)
composition.form([
	subsequence.Section("sparse", bars=4, energy=0.45),
	subsequence.Section("balanced", bars=4, energy=0.65),
	subsequence.Section("filtered", bars=4, energy=0.80),
	subsequence.Section("anchored", bars=4, energy=0.90),
], loop=True)


@composition.pattern(channel=1, beats=4)
def chords (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Voice-led harmonic bed supporting the Bresenham pulse study."""

	energy = p.section.energy if p.section else 0.6
	low = int(54 + energy * 12)
	p.chord(chord, root=60, beat=0.0, duration=3.6, velocity=(low, low + 14), inversion=p.cycle % 2)


@composition.pattern(channel=2, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Warm bass pulse aligned to bar downbeats and beat 3."""

	root = chord.bass_note(48)
	p.note(root, beat=0.0, duration=1.6, velocity=(82, 96))
	p.note(root, beat=2.0, duration=1.2, velocity=(74, 88))


@composition.pattern(channel=10, beats=4)
def bresenham_drums (p: subsequence.PatternBuilder) -> None:

	"""Compare pulses, probability, and no_overlap with p.bresenham."""

	name = p.section.name if p.section else "sparse"
	p.hit_steps(KICK, [0, 4], velocity=(108, 118), duration=0.1)

	if name == "sparse":
		p.bresenham(KICK, pulses=3, velocity=(94, 106), duration=0.12)
		p.bresenham(HAT, pulses=8, velocity=(58, 74), duration=0.08)

	elif name == "balanced":
		p.bresenham(KICK, pulses=5, velocity=(96, 108), duration=0.12)
		p.bresenham(SNARE, pulses=3, velocity=(82, 94), duration=0.12)
		p.bresenham(HAT, pulses=10, velocity=(56, 72), duration=0.08)

	elif name == "filtered":
		p.bresenham(KICK, pulses=8, velocity=(90, 104), duration=0.12, probability=0.65)
		p.bresenham(HAT, pulses=12, velocity=(54, 72), duration=0.08, probability=0.65)

	else:
		p.bresenham(KICK, pulses=5, velocity=(96, 108), duration=0.12, no_overlap=True)
		p.bresenham(SNARE, pulses=5, velocity=(84, 98), duration=0.12)
		p.bresenham(HAT, pulses=12, velocity=(58, 76), duration=0.08, probability=0.80)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
