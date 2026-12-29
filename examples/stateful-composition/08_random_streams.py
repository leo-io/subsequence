"""Didactic example 08 - comp.seed, comp.seed_for, seed and rng isolation.

Demonstrates ``composition.seed`` and ``composition.seed_for(name)`` deriving
independent, registration-order-invariant random streams for ``lead`` and
``bass`` over D-minor harmony.

Renders 16 bars to ``08_random_streams.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
BASS_CHANNEL = 2
PAD_CHANNEL = 3

composition = subsequence.Composition(bpm=120, key="D", scale="minor", seed=42)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)


@composition.pattern(channel=LEAD_CHANNEL, bars=1)
def lead (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Draw chord-aware upper notes from the named lead stream."""

	tones = chord.tones(root=62, count=5)
	for i in range(4):
		p.note(p.rng.choice(tones), beat=i * 1.0, duration=0.45, velocity=(72, 92))


@composition.pattern(channel=BASS_CHANNEL, bars=1)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Draw bass rhythms independently from the named bass stream."""

	low = chord.bass_note(48, octave_offset=-1)
	beat_offset = p.rng.choice((0.0, 0.5))
	p.note(low, beat=0.0, duration=1.8, velocity=(82, 94))
	p.note(low + 7 if beat_offset == 0.0 else chord.root_note(48), beat=2.0 + beat_offset, duration=1.2, velocity=(68, 80))


@composition.pattern(channel=PAD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain gentle D-minor harmony tying both seeded streams together."""

	p.chord(chord, root=48, count=3, velocity=(44, 56), legato=0.92)


if __name__ == "__main__":

	print("Composition seed", composition.seed)
	for name in ("lead", "bass"):
		print(name, composition.seed_for(name))
	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
