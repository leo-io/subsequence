"""Example 09 - p.sequence polymetric parameter cycling.

Showcases ``PatternBuilder.sequence()`` cycling chord-tone pitches, velocity
levels, and gate durations independently against 8 trigger steps across four
sections, contrasting ``grid=16``, ``grid=8``, trigger probability, and the
``velocity=`` scalar override - paired with voice-led harmony and bass.

Renders 16 bars to ``09_p_sequence.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

STEPS_16 = [0, 2, 4, 5, 8, 10, 12, 14]
STEPS_8 = [0, 1, 2, 3, 4, 5, 6, 7]
VELOCITIES_2 = [104, 72]
DURATIONS_4 = [0.08, 0.16, 0.24, 0.4]
SEED = 42

composition = subsequence.Composition(bpm=118, key="C", scale="minor", seed=SEED)
composition.harmony(progression=["Cm7", "Abmaj7", "Fm7", "Bb7"], cycle_beats=4)
composition.form([
	subsequence.Section("grid16", bars=4, energy=0.50),
	subsequence.Section("grid8", bars=4, energy=0.70),
	subsequence.Section("probabilistic", bars=4, energy=0.80),
	subsequence.Section("even_accent", bars=4, energy=0.90),
], loop=True)


@composition.pattern(channel=2, beats=4)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Voice-led chords supporting the polymetric sequence."""

	energy = p.section.energy if p.section else 0.6
	low = int(48 + energy * 12)
	p.chord(chord, root=48, beat=0.0, duration=3.7, velocity=(low, low + 12), inversion=p.cycle % 2)


@composition.pattern(channel=3, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Subtle bass anchor following the harmonic roots."""

	root = chord.bass_note(48)
	p.note(root, beat=0.0, duration=1.8, velocity=(82, 96))
	p.note(root, beat=2.0, duration=1.4, velocity=(74, 88))


@composition.pattern(channel=1, beats=4)
def sequence_lead (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Cycle chord tones, velocities, and durations via p.sequence."""

	name = p.section.name if p.section else "grid16"
	pitches = chord.tones(root=60)[:3]

	if name == "grid16":
		p.sequence(STEPS_16, pitches, velocities=VELOCITIES_2, durations=DURATIONS_4, grid=16, probability=1.0)

	elif name == "grid8":
		p.sequence(STEPS_8, pitches, velocities=VELOCITIES_2, durations=DURATIONS_4, grid=8, probability=1.0)

	elif name == "probabilistic":
		p.sequence(STEPS_16, pitches, velocities=VELOCITIES_2, durations=DURATIONS_4, grid=16, probability=0.75)

	else:
		p.sequence(STEPS_16, pitches, velocity=(82, 104), durations=DURATIONS_4, grid=16, probability=1.0)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
