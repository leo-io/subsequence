"""Example 04 - p.cellular_1d elementary Wolfram cellular automata.

Showcases ``PatternBuilder.cellular_1d()`` across four sections, comparing
chaotic Rule 30 against Sierpinski Rule 90, fixed vs advancing generations,
trigger probability, and ``no_overlap=True`` - paired with voice-led harmony
and bass.

Renders 16 bars to ``04_p_cellular_1d.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

KICK = 36
SNARE = 38
HAT = 42
SEED = 42

composition = subsequence.Composition(bpm=120, key="C", scale="minor", seed=SEED)
composition.harmony(progression=["Cm7", "Abmaj7", "Fm7", "G7"], cycle_beats=4)
composition.form([
	subsequence.Section("rule30", bars=4, energy=0.50),
	subsequence.Section("rule90", bars=4, energy=0.65),
	subsequence.Section("evolving", bars=4, energy=0.80),
	subsequence.Section("layered", bars=4, energy=0.90),
], loop=True)


@composition.pattern(channel=1, beats=4)
def chords (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Voice-led chords tracing the harmonic cycle."""

	energy = p.section.energy if p.section else 0.6
	low = int(52 + energy * 14)
	p.chord(chord, root=60, beat=0.0, duration=3.5, velocity=(low, low + 14), inversion=p.cycle % 2)


@composition.pattern(channel=2, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Driving bass root note anchoring each bar."""

	root = chord.bass_note(48)
	p.note(root, beat=0.0, duration=1.5, velocity=(84, 98))
	p.note(root, beat=2.0, duration=1.2, velocity=(74, 88))


@composition.pattern(channel=10, beats=4)
def ca_drums (p: subsequence.PatternBuilder) -> None:

	"""Generate percussion rows from Wolfram CA rules 30 and 90."""

	name = p.section.name if p.section else "rule30"
	p.hit_steps(KICK, [0], velocity=(108, 118), duration=0.12)

	if name == "rule30":
		p.cellular_1d(SNARE, rule=30, generation=2, velocity=(76, 90), duration=0.1)

	elif name == "rule90":
		p.cellular_1d(SNARE, rule=90, generation=2, velocity=(78, 92), duration=0.1)
		p.cellular_1d(HAT, rule=90, generation=1, velocity=(54, 70), duration=0.08)

	elif name == "evolving":
		p.cellular_1d(HAT, rule=30, generation=None, velocity=(56, 74), duration=0.08, probability=0.75)
		p.cellular_1d(SNARE, rule=30, generation=None, velocity=(74, 88), duration=0.1, probability=0.65)

	else:
		p.cellular_1d(KICK, rule=90, generation=None, velocity=(90, 104), duration=0.12, no_overlap=True)
		p.cellular_1d(HAT, rule=30, generation=None, velocity=(58, 76), duration=0.08, probability=0.80)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
