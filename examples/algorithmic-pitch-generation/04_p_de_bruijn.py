"""Didactic example 04 - p.de_bruijn exhaustive n-tuple pitch traversal.

Demonstrates ``PatternBuilder.de_bruijn(pitches, window, spacing, velocity,
duration, seed, rng)`` cycling through ``B(2, 2)``, ``B(2, 3)``, ``B(3, 2)``,
and ``B(3, 3)`` with auto-fit and fixed spacing over C-minor harmony.

Renders 16 bars to ``04_p_de_bruijn.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
PAD_CHANNEL = 2
BASS_CHANNEL = 3
SEED = 55
POOL_2 = [60, 67]
POOL_3 = [60, 63, 67]

composition = subsequence.Composition(bpm=108, key="C", scale="minor", seed=SEED)
composition.form([
	subsequence.Section("b_2_2", bars=4),
	subsequence.Section("b_2_3", bars=4),
	subsequence.Section("b_3_2", bars=4),
	subsequence.Section("b_3_3", bars=4),
], loop=True)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def lead (p: subsequence.PatternBuilder) -> None:

	"""Play B(2,2), B(2,3), B(3,2), and B(3,3) with auto-fit vs fixed spacing."""

	sec = p.section.name if p.section is not None else "b_2_2"
	auto_fit = (p.cycle % 4) < 2
	if sec == "b_2_2":
		p.de_bruijn(POOL_2, window=2, spacing=None if auto_fit else 0.5, velocity=(72, 90), duration=0.35)
	elif sec == "b_2_3":
		p.de_bruijn(POOL_2, window=3, spacing=None if auto_fit else 0.5, velocity=(72, 90), duration=0.3)
	elif sec == "b_3_2":
		p.de_bruijn(POOL_3, window=2, spacing=None if auto_fit else 0.25, velocity=(68, 88), duration=0.2)
	else:
		p.de_bruijn(POOL_3, window=3, spacing=None if auto_fit else 0.125, velocity=(62, 84), duration=0.1)


@composition.pattern(channel=PAD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain gentle C-minor harmony beneath the de Bruijn traversal."""

	p.chord(chord, root=48, count=3, velocity=(46, 58), legato=0.92)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
