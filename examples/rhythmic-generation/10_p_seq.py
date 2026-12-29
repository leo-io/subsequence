"""Example 10 - p.seq mini-notation rhythmic sequencing.

Showcases ``PatternBuilder.seq()`` across four sections exercising numeric
MIDI pitches derived from the live chord, default-pitch trigger strings
(``x``), rests (``~`` and ``.``), subdivisions (``[a b]``), sustain (``_``),
and probabilistic attacks (``x?0.6``) - framed by voice-led harmony and bass.

Renders 16 bars to ``10_p_seq.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

SEED = 42

composition = subsequence.Composition(bpm=116, key="C", scale="minor", seed=SEED)
composition.harmony(progression=["Cm7", "Bb7", "Abmaj7", "G7"], cycle_beats=4)
composition.form([
	subsequence.Section("pitched", bars=4, energy=0.50),
	subsequence.Section("trigger", bars=4, energy=0.65),
	subsequence.Section("sustain", bars=4, energy=0.78),
	subsequence.Section("chance", bars=4, energy=0.90),
], loop=True)


@composition.pattern(channel=2, beats=4)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustained voice-led chords under the mini-notation line."""

	energy = p.section.energy if p.section else 0.6
	low = int(48 + energy * 12)
	p.chord(chord, root=48, beat=0.0, duration=3.8, velocity=(low, low + 12), inversion=p.cycle % 2)


@composition.pattern(channel=3, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Grounded bass line tracking each chord root."""

	root = chord.bass_note(48)
	p.note(root, beat=0.0, duration=1.6, velocity=(82, 96))
	p.note(root, beat=2.0, duration=1.4, velocity=(74, 88))


@composition.pattern(channel=1, beats=4)
def seq_melody (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Exercise subdivisions, rests, sustain, and probabilistic mini-notation."""

	name = p.section.name if p.section else "pitched"
	tones = chord.tones(root=60)
	t0 = tones[0]
	t1 = tones[1 % len(tones)]
	t2 = tones[2 % len(tones)]
	t3 = t0 + 12

	if name == "pitched":
		p.seq(f"{t0} ~ {t1} [{t2} {t3}]", velocity=(82, 98))

	elif name == "trigger":
		p.seq("x . x [x x]", pitch=t1, velocity=(78, 94))

	elif name == "sustain":
		p.seq(f"{t0} _ {t1} _ {t2} [{t3} {t2}]", velocity=(80, 96))

	else:
		p.seq("x x?0.6 [x x?0.6] . x?0.6 _", pitch=t2, velocity=(74, 96))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
