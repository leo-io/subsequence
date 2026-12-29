"""Example 08 - p.golden irrational low-discrepancy placement.

Showcases ``PatternBuilder.golden()`` placing events at sorted irrational
positions ``frac(i * phi) * bar_length``. Moves from a single chord tone to
the live chord's full tone pool, varying event count, duration, and
``(low, high)`` velocity tuples - framed by voice-led pads and bass.

Renders 16 bars to ``08_p_golden.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

SEED = 42

composition = subsequence.Composition(bpm=112, key="C", scale="minor", seed=SEED)
composition.harmony(progression=["Cm7", "Abmaj7", "Ebmaj7", "Bb7"], cycle_beats=4)
composition.form([
	subsequence.Section("sparse_root", bars=4, energy=0.45),
	subsequence.Section("dense_root", bars=4, energy=0.60),
	subsequence.Section("chord_pool", bars=4, energy=0.78),
	subsequence.Section("legato_bloom", bars=4, energy=0.92),
], loop=True)


@composition.pattern(channel=2, beats=4)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Soft voice-led chords below the shimmering golden-ratio figure."""

	energy = p.section.energy if p.section else 0.5
	low = int(46 + energy * 12)
	p.chord(chord, root=48, beat=0.0, duration=3.8, velocity=(low, low + 12), inversion=p.cycle % 2)


@composition.pattern(channel=3, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Deep pedal bass sustaining each bar's root."""

	p.note(chord.bass_note(48), beat=0.0, duration=3.6, velocity=(74, 88))


@composition.pattern(channel=1, beats=4)
def golden_arp (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Scatter chord tones at golden-ratio positions across sections."""

	name = p.section.name if p.section else "sparse_root"
	pool = chord.tones(root=60)
	top_tone = pool[0]

	if name == "sparse_root":
		p.golden(top_tone, count=5, velocity=(72, 86), duration=0.14)

	elif name == "dense_root":
		p.golden(top_tone, count=8, velocity=(74, 90), duration=0.22)

	elif name == "chord_pool":
		p.golden(pool, count=8, velocity=(70, 92), duration=0.18)

	else:
		p.golden(pool, count=10, velocity=(62, 108), duration=0.45)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
