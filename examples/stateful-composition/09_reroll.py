"""Didactic example 09 - comp.reroll independent stream regeneration.

Demonstrates ``composition.reroll(name, seed=...)`` updating only the named
pattern's effective seed while leaving other named streams (such as ``bass``)
untouched.

Renders 16 bars to ``09_reroll.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
BASS_CHANNEL = 2
PAD_CHANNEL = 3

composition = subsequence.Composition(bpm=120, key="C", scale="minor", seed=42)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)

composition.reroll("lead", seed=12345)


@composition.pattern(channel=LEAD_CHANNEL, bars=1)
def lead (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Render chord-aware lead choices from the rerolled effective seed."""

	tones = chord.tones(root=60, count=5)
	for i in range(4):
		p.note(p.rng.choice(tones), beat=i * 1.0, duration=0.5, velocity=(72, 90))


@composition.pattern(channel=BASS_CHANNEL, bars=1)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Render bass choices from its untouched effective seed."""

	low = chord.bass_note(48, octave_offset=-1)
	p.note(low, beat=0.0, duration=2.4, velocity=(82, 94))
	if p.rng.random() < 0.7:
		p.note(chord.root_note(48), beat=3.0, duration=0.75, velocity=(66, 78))


@composition.pattern(channel=PAD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain gentle C-minor chords beneath the rerolled lead."""

	p.chord(chord, root=48, count=3, velocity=(44, 56), legato=0.92)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
