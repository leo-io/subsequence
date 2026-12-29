"""Example 12 - p.repeat regular ostinatos and pulses.

Showcases ``PatternBuilder.repeat()`` across four sections, contrasting 16th,
8th, and quarter-note spacing, crisp vs overlapping gate durations, and fixed
vs ``(low, high)`` velocity tuples - paired with voice-led harmony and bass.

Renders 16 bars to ``12_p_repeat.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

HAT = 42
KICK = 36
SEED = 42

composition = subsequence.Composition(bpm=120, key="C", scale="minor", seed=SEED)
composition.harmony(progression=["Cm7", "Fm7", "Abmaj7", "G7"], cycle_beats=4)
composition.form([
	subsequence.Section("sixteenths", bars=4, energy=0.55),
	subsequence.Section("eighths", bars=4, energy=0.68),
	subsequence.Section("overlapping", bars=4, energy=0.82),
	subsequence.Section("quarters", bars=4, energy=0.45),
], loop=True)


@composition.pattern(channel=1, beats=4)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Voice-led chords floating over the regular pulse grid."""

	energy = p.section.energy if p.section else 0.6
	low = int(52 + energy * 14)
	p.chord(chord, root=60, beat=0.0, duration=3.7, velocity=(low, low + 14), inversion=p.cycle % 2)


@composition.pattern(channel=2, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Half-note bass pulse providing harmonic weight."""

	root = chord.bass_note(48)
	p.note(root, beat=0.0, duration=1.8, velocity=(82, 96))
	p.note(root, beat=2.0, duration=1.6, velocity=(74, 88))


@composition.pattern(channel=10, beats=4)
def repeat_drums (p: subsequence.PatternBuilder) -> None:

	"""Compare spacing, duration, and velocity ranges in p.repeat."""

	name = p.section.name if p.section else "sixteenths"

	if name == "sixteenths":
		p.repeat(HAT, spacing=0.25, velocity=80, duration=0.1)
		p.repeat(KICK, spacing=1.0, velocity=108, duration=0.15)

	elif name == "eighths":
		p.repeat(HAT, spacing=0.5, velocity=84, duration=0.6)
		p.repeat(KICK, spacing=1.0, velocity=108, duration=0.15)

	elif name == "overlapping":
		p.repeat(HAT, spacing=0.25, velocity=(56, 102), duration=0.6)
		p.repeat(KICK, spacing=1.0, velocity=(96, 116), duration=0.22)

	else:
		p.repeat(KICK, spacing=1.0, velocity=(82, 114), duration=0.35)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
