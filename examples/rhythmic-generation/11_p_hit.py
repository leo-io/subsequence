"""Example 11 - p.hit and p.hit_steps explicit placement.

Compares ``PatternBuilder.hit()`` (float beat positions) with
``PatternBuilder.hit_steps()`` (0-based grid indices with trigger
probability), contrasting crisp vs sustained durations across four sections -
framed by voice-led harmony and bass.

Renders 16 bars to ``11_p_hit.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

KICK = 36
SNARE = 38
GRID = 16
SEED = 42

composition = subsequence.Composition(bpm=120, key="C", scale="minor", seed=SEED)
composition.harmony(progression=["Cm7", "Abmaj7", "Ebmaj7", "Bb7"], cycle_beats=4)
composition.form([
	subsequence.Section("float_beats", bars=4, energy=0.50),
	subsequence.Section("step_indices", bars=4, energy=0.65),
	subsequence.Section("sustained", bars=4, energy=0.80),
	subsequence.Section("probabilistic", bars=4, energy=0.90),
], loop=True)


@composition.pattern(channel=1, beats=4)
def chords (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Voice-led chords complementing the explicit beat/step study."""

	energy = p.section.energy if p.section else 0.6
	low = int(52 + energy * 14)
	p.chord(chord, root=60, beat=0.0, duration=3.6, velocity=(low, low + 14), inversion=p.cycle % 2)


@composition.pattern(channel=2, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Bass hits aligned with the tresillo kick positions."""

	root = chord.bass_note(48)
	p.hit(root, [0.0, 1.5, 3.0], duration=0.45, velocity=(82, 96))


@composition.pattern(channel=10, beats=4)
def hit_drums (p: subsequence.PatternBuilder) -> None:

	"""Contrast p.hit float positions and p.hit_steps grid indices."""

	name = p.section.name if p.section else "float_beats"

	if name == "float_beats":
		p.hit(KICK, [0.0, 1.5, 3.0], velocity=(100, 114), duration=0.08)

	elif name == "step_indices":
		p.hit_steps(KICK, [0, 6, 12], velocity=(100, 114), duration=0.08, grid=GRID)

	elif name == "sustained":
		p.hit_steps(KICK, [0, 6, 12], velocity=(98, 110), duration=0.45, grid=GRID)
		p.hit_steps(SNARE, [4, 12], velocity=(80, 94), duration=0.14, grid=GRID)

	else:
		p.hit_steps(KICK, [0, 6, 12], velocity=(98, 112), duration=0.16, grid=GRID)
		p.hit_steps(SNARE, [2, 4, 6, 10, 12, 14], velocity=(74, 90), duration=0.1, grid=GRID, probability=0.6)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
