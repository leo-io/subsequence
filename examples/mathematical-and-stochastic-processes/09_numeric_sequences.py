"""Didactic example 09 - numeric and attractor sequence generators.

Demonstrates ``de_bruijn()``, ``fibonacci()``, ``recaman()``, and
``lorenz_attractor()`` mapped onto one shared C-minor pitch pool over
voice-led harmony and bass.

Renders 16 bars to ``09_numeric_sequences.mid``.
"""

import pathlib

import subsequence
import subsequence.sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
PAD_CHANNEL = 2
BASS_CHANNEL = 3
PITCH_POOL = [60, 62, 63, 65, 67, 68, 70, 72]

DB_2_2 = su.de_bruijn(k=2, n=2)
DB_2_3 = su.de_bruijn(k=2, n=3)
FIB_01 = su.fibonacci(count=16, a=0, b=1, modulus=7)
FIB_11 = su.fibonacci(count=16, a=1, b=1, modulus=7)
REC_A = su.recaman(count=16, start=0, skip=0)
REC_B = su.recaman(count=16, start=2, skip=4)
LOR_A = su.lorenz_attractor(steps=16, x0=0.1, start=0)
LOR_B = su.lorenz_attractor(steps=16, x0=0.100001, start=16)

composition = subsequence.Composition(bpm=116, key="C", scale="minor", seed=1)
composition.form([
	subsequence.Section("de_bruijn", bars=4),
	subsequence.Section("fibonacci", bars=4),
	subsequence.Section("recaman", bars=4),
	subsequence.Section("lorenz", bars=4),
], loop=True)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def numeric_part (p: subsequence.PatternBuilder) -> None:

	"""Step through de Bruijn, Fibonacci, Recaman, and Lorenz sequences."""

	sec = p.section.name if p.section is not None else "de_bruijn"
	if sec == "lorenz":
		pts = LOR_A if p.cycle % 2 == 0 else LOR_B
		for i, (x, y, z) in enumerate(pts):
			pitch = PITCH_POOL[int(max(0.0, min(0.999, x)) * len(PITCH_POOL))]
			vel = round(48 + max(0.0, min(1.0, y)) * 66)
			dur = 0.1 + max(0.0, min(1.0, z)) * 0.14
			p.note(pitch=pitch, beat=i * 0.25, velocity=vel, duration=dur)
		return

	if sec == "de_bruijn":
		seq = DB_2_2 if p.cycle % 2 == 0 else DB_2_3
	elif sec == "fibonacci":
		seq = FIB_01 if p.cycle % 2 == 0 else FIB_11
	else:
		seq = REC_A if p.cycle % 2 == 0 else REC_B

	for i in range(16):
		vel = (76, 92) if i % 4 == 0 else (62, 78)
		p.note(pitch=PITCH_POOL[seq[i % len(seq)] % len(PITCH_POOL)], beat=i * 0.25, velocity=vel, duration=0.2)


@composition.pattern(channel=PAD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain gentle C-minor harmony behind the numeric sequences."""

	p.chord(chord, root=48, count=3, velocity=(46, 58), legato=0.92)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
