"""Example 01 - p.euclidean Bjorklund pulse distribution.

Showcases ``PatternBuilder.euclidean()`` distributing pulses as evenly as
possible across a 16-step grid across four formal sections, contrasting
pulse density, trigger probability, and ``no_overlap=True`` against a
preplaced anchor - framed by voice-led minor harmony and a bass line.

Renders 16 bars to ``01_p_euclidean.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

KICK = 36
SNARE = 38
HAT = 42
SEED = 42

composition = subsequence.Composition(bpm=118, key="C", scale="minor", seed=SEED)
composition.harmony(progression=["Cm7", "Abmaj7", "Ebmaj7", "Bb7"], cycle_beats=4)
composition.form([
	subsequence.Section("tresillo", bars=4, energy=0.45),
	subsequence.Section("cinquillo", bars=4, energy=0.65),
	subsequence.Section("probabilistic", bars=4, energy=0.80),
	subsequence.Section("interlock", bars=4, energy=0.90),
], loop=True)


@composition.pattern(channel=1, beats=4)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustained voice-led chords outlining the minor progression."""

	energy = p.section.energy if p.section else 0.6
	low = int(52 + energy * 14)
	p.chord(chord, root=60, beat=0.0, duration=3.8, velocity=(low, low + 14), inversion=p.cycle % 2)


@composition.pattern(channel=2, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Syncopated bass pedal anchoring each bar."""

	root = chord.bass_note(48)
	p.note(root, beat=0.0, duration=1.2, velocity=(84, 98))
	p.note(root, beat=2.5, duration=0.8, velocity=(74, 88))


@composition.pattern(channel=10, beats=4)
def euclidean_drums (p: subsequence.PatternBuilder) -> None:

	"""Drive kick, snare, and hi-hat via p.euclidean across sections."""

	name = p.section.name if p.section else "tresillo"
	p.hit_steps(KICK, [0, 4], velocity=(108, 118), duration=0.1)

	if name == "tresillo":
		p.euclidean(KICK, pulses=3, velocity=(94, 106), duration=0.12)
		p.euclidean(HAT, pulses=8, velocity=(58, 76), duration=0.08)

	elif name == "cinquillo":
		p.euclidean(KICK, pulses=5, velocity=(96, 108), duration=0.12)
		p.euclidean(SNARE, pulses=3, velocity=(80, 94), duration=0.12)
		p.euclidean(HAT, pulses=11, velocity=(56, 74), duration=0.08)

	elif name == "probabilistic":
		p.euclidean(KICK, pulses=8, velocity=(90, 104), duration=0.12, probability=0.65)
		p.euclidean(HAT, pulses=12, velocity=(54, 72), duration=0.08, probability=0.70)
		p.euclidean(SNARE, pulses=4, velocity=(82, 96), duration=0.12)

	else:
		p.euclidean(KICK, pulses=5, velocity=(96, 110), duration=0.12, no_overlap=True)
		p.euclidean(SNARE, pulses=5, velocity=(84, 98), duration=0.12)
		p.euclidean(HAT, pulses=13, velocity=(60, 78), duration=0.08, probability=0.80)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
