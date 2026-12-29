"""Example 13 - p.ghost_fill dynamic ghost notes around anchors.

Showcases ``PatternBuilder.ghost_fill()`` filling quiet snare ghost notes
around preplaced kick/snare backbeat anchors, contrasting ``density=0.0`` vs
``0.35``, ``"uniform"`` vs ``"offbeat"`` bias, per-step velocity lists, and
``no_overlap`` - framed by voice-led harmony and bass.

Renders 16 bars to ``13_p_ghost_fill.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

KICK = 36
SNARE = 38
GRID = 16
SEED = 42

composition = subsequence.Composition(bpm=112, key="C", scale="minor", seed=SEED)
composition.harmony(progression=["Cm7", "Bb7", "Abmaj7", "Bb7"], cycle_beats=4)
composition.form([
	subsequence.Section("dry", bars=4, energy=0.45),
	subsequence.Section("uniform", bars=4, energy=0.65),
	subsequence.Section("offbeat", bars=4, energy=0.80),
	subsequence.Section("layered", bars=4, energy=0.90),
], loop=True)


@composition.pattern(channel=1, beats=4)
def chords (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Warm voice-led chords accentuating the pocket groove."""

	energy = p.section.energy if p.section else 0.6
	low = int(52 + energy * 14)
	p.chord(chord, root=60, beat=0.0, duration=3.6, velocity=(low, low + 14), inversion=p.cycle % 2)


@composition.pattern(channel=2, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Pocket bass line locking to kick steps 0 and 8."""

	root = chord.bass_note(48)
	p.note(root, beat=0.0, duration=1.1, velocity=(88, 102))
	p.note(root, beat=2.0, duration=1.1, velocity=(82, 96))


@composition.pattern(channel=10, beats=4)
def ghost_drums (p: subsequence.PatternBuilder) -> None:

	"""Layer dynamic snare ghost notes around kick/snare anchors."""

	name = p.section.name if p.section else "dry"
	p.hit_steps(KICK, [0, 8], velocity=(108, 118), duration=0.12)
	p.hit_steps(SNARE, [4, 12], velocity=(104, 114), duration=0.12)

	if name == "dry":
		p.ghost_fill(SNARE, density=0.0, velocity=32, bias="uniform", no_overlap=True, grid=GRID, duration=0.08)

	elif name == "uniform":
		p.ghost_fill(SNARE, density=0.35, velocity=34, bias="uniform", no_overlap=True, grid=GRID, duration=0.08)

	elif name == "offbeat":
		per_step = [28, 36, 44, 32] * 4
		p.ghost_fill(SNARE, density=0.35, velocity=34, velocities=per_step, bias="offbeat", no_overlap=True, grid=GRID, duration=0.08)

	else:
		p.ghost_fill(SNARE, density=0.40, velocity=34, velocities=(26, 48), bias="offbeat", no_overlap=False, grid=GRID, duration=0.08)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
