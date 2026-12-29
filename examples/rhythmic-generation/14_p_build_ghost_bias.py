"""Example 14 - p.build_ghost_bias metric probability weights.

Showcases ``PatternBuilder.build_ghost_bias(grid, bias, beats=4)`` generating
metric weight tables for ``uniform``, ``offbeat``, ``before``, and ``e_and_a``
and feeding them directly into ``p.ghost_fill()`` across four sections -
framed by voice-led harmony and bass.

Renders 16 bars to ``14_p_build_ghost_bias.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

KICK = 36
SNARE = 38
GRID = 16
SEED = 42

BIAS_TABLES = {
	name: subsequence.PatternBuilder.build_ghost_bias(grid=GRID, bias=name, beats=4)
	for name in ("uniform", "offbeat", "before", "e_and_a")
}

composition = subsequence.Composition(bpm=112, key="C", scale="minor", seed=SEED)
composition.harmony(progression=["Cm7", "Fm7", "Abmaj7", "Bb7"], cycle_beats=4)
composition.form([
	subsequence.Section("uniform", bars=4, energy=0.50),
	subsequence.Section("offbeat", bars=4, energy=0.65),
	subsequence.Section("before", bars=4, energy=0.80),
	subsequence.Section("e_and_a", bars=4, energy=0.90),
], loop=True)


@composition.pattern(channel=1, beats=4)
def chords (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Voice-led chords framing each ghost-note bias profile."""

	energy = p.section.energy if p.section else 0.6
	low = int(52 + energy * 14)
	p.chord(chord, root=60, beat=0.0, duration=3.6, velocity=(low, low + 14), inversion=p.cycle % 2)


@composition.pattern(channel=2, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Solid root bass locking to the backbeat anchors."""

	root = chord.bass_note(48)
	p.note(root, beat=0.0, duration=1.2, velocity=(86, 100))
	p.note(root, beat=2.0, duration=1.2, velocity=(80, 94))


@composition.pattern(channel=10, beats=4)
def bias_drums (p: subsequence.PatternBuilder) -> None:

	"""Drive p.ghost_fill with prebuilt tables from build_ghost_bias."""

	name = p.section.name if p.section else "uniform"
	table = BIAS_TABLES[name]
	p.hit_steps(KICK, [0, 8], velocity=(108, 118), duration=0.12)
	p.hit_steps(SNARE, [4, 12], velocity=(104, 114), duration=0.12)
	p.ghost_fill(SNARE, density=0.45, velocity=38, bias=table, no_overlap=True, grid=GRID, duration=0.08)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
