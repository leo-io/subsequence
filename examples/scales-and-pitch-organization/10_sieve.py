"""Didactic example 10 - sieve, residual_class, and Sieve algebra.

Demonstrates Xenakis-style sieve utilities:

- ``subsequence.sieve([(3, 0), (4, 0)], hi=24, lo=0)``: union over ``[lo, hi)``.
- ``subsequence.residual_class(modulus, residue)``: Boolean algebra via
  ``|`` (union), ``&`` (intersection), and ``~`` (complement).

Four sections cycle through union, intersection, complement, and reversed
union sieves mapped onto both pitch offsets and a harmonic rhythmic mask.

Renders 16 bars to ``10_sieve.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

PITCH_CHANNEL = 1
RHYTHM_CHANNEL = 2
CHORD_CHANNEL = 3

LO = 0
HI = 24
UNION_SIEVE = subsequence.sieve([(3, 0), (4, 0)], hi=HI, lo=LO)
INTER_SIEVE = [n for n in range(LO, HI) if n in (subsequence.residual_class(3, 0) & subsequence.residual_class(4, 0))]
COMP_SIEVE = [n for n in range(LO, HI) if n in (~subsequence.residual_class(2, 0))]
RHYTHM_STEPS = [n for n in UNION_SIEVE if n < 16]

composition = subsequence.Composition(bpm=116, key="C", scale="chromatic", seed=42)
composition.form([
	subsequence.Section("union", bars=4),
	subsequence.Section("intersection", bars=4),
	subsequence.Section("complement", bars=4),
	subsequence.Section("reversed_union", bars=4),
], loop=True)
composition.harmony(style="suspended", cycle_beats=4)


@composition.pattern(channel=PITCH_CHANNEL, beats=4)
def sieve_pitches (p: subsequence.PatternBuilder) -> None:

	"""Cycle through union, intersection, complement, and reversed sieves."""

	sec_name = p.section.name if p.section is not None else "union"
	if sec_name == "union":
		offsets = UNION_SIEVE
	elif sec_name == "intersection":
		offsets = INTER_SIEVE
	elif sec_name == "complement":
		offsets = COMP_SIEVE
	else:
		offsets = list(reversed(UNION_SIEVE))

	spacing = 4.0 / len(offsets)
	for i, offset in enumerate(offsets):
		p.note(48 + offset, beat=i * spacing, duration=spacing * 0.85, velocity=(74, 88) if i == 0 else (60, 74))


@composition.pattern(channel=RHYTHM_CHANNEL, beats=4)
def sieve_pulse (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Articulate the union sieve modulo 16 on the active chord's bass note."""

	root = chord.bass_note(48, octave_offset=-1)
	for step in RHYTHM_STEPS:
		p.note(root, beat=step * 0.25, duration=0.18, velocity=(72, 86) if step % 4 == 0 else (52, 66))


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain gentle suspended harmony beneath the sieve patterns."""

	p.chord(chord, root=60, count=3, velocity=(44, 56), legato=0.92)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
