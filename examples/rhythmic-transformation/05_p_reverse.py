"""Example 05 - p.reverse temporal retrograde involution.

Showcases ``PatternBuilder.reverse()`` mirroring an asymmetric melodic figure
in time and demonstrating that reversing twice restores the original phrase -
framed by voice-led Dorian harmony and a pedal bass line.

Renders 16 bars to ``05_p_reverse.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

SEED = 42

composition = subsequence.Composition(bpm=112, key="D", scale="dorian", seed=SEED)
composition.harmony(progression=["Dm7", "G7", "Cmaj7", "Dm7"], cycle_beats=4)
composition.form([
	subsequence.Section("prime", bars=4, energy=0.50),
	subsequence.Section("retrograde", bars=4, energy=0.72),
	subsequence.Section("round_trip", bars=4, energy=0.62),
	subsequence.Section("mirror_finale", bars=4, energy=0.85),
], loop=True)


@composition.pattern(channel=2, beats=4)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustained voice-led Dorian chords supporting the retrograde lead."""

	energy = p.section.energy if p.section else 0.6
	low = int(48 + energy * 12)
	p.chord(chord, root=48, beat=0.0, duration=3.8, velocity=(low, low + 12), inversion=p.cycle % 2)


@composition.pattern(channel=3, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Grounded bass root marking each bar's harmonic change."""

	p.note(chord.bass_note(48), beat=0.0, duration=3.4, velocity=(74, 88))


@composition.pattern(channel=1, beats=4)
def reverse_lead (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Alternate prime, retrograde, and double-reverse chord-tone phrase."""

	tones = chord.tones(root=60)
	t0 = tones[0]
	t1 = tones[1 % len(tones)]
	t2 = tones[2 % len(tones)]

	p.note(t0, beat=0.5, velocity=(86, 100), duration=0.5)
	p.note(t1, beat=1.5, velocity=(76, 90), duration=0.25)
	p.note(t2, beat=2.5, velocity=(82, 96), duration=0.75)

	name = p.section.name if p.section else "prime"
	if name in ("retrograde", "mirror_finale"):
		p.reverse()
	elif name == "round_trip":
		p.reverse().reverse()


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
