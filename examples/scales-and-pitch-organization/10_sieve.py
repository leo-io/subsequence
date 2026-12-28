"""Didactic example 10 - sieve, residual_class, and Sieve algebra.

Focuses on Xenakis-style sieve utilities in ``subsequence.sequence_utils``:

- ``sieve(classes, hi, lo=0)``: Returns a sorted list of integers in the
  half-open range ``[lo, hi)`` matching the union of ``(modulus, residue)``
  residual classes. Note the parameter order: **``hi`` comes before ``lo``!**
- ``residual_class(modulus, residue)``: Constructs a ``Sieve`` object that
  supports Boolean lattice operators:
  - ``|`` (union)
  - ``&`` (intersection)
  - ``~`` (complement)

Over ``[0, 24)`` (``lo=0, hi=24``), compares:
1. ``sieve([(3, 0), (4, 0)], hi=24, lo=0)`` vs
   ``(residual_class(3, 0) | residual_class(4, 0))``.
2. Intersection ``residual_class(3, 0) & residual_class(4, 0)`` (every 12th).
3. Complement ``~residual_class(2, 0)`` (odd integers).

Uses the sieve outputs both as MIDI pitch offsets and as rhythmic step masks.

Renders 16 bars to ``10_sieve.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

PITCH_CHANNEL = 1
RHYTHM_CHANNEL = 2

LO = 0
HI = 24

sieve_list = subsequence.sieve([(3, 0), (4, 0)], hi=HI, lo=LO)
union_sieve = subsequence.residual_class(3, 0) | subsequence.residual_class(4, 0)
inter_sieve = subsequence.residual_class(3, 0) & subsequence.residual_class(4, 0)
comp_sieve = ~subsequence.residual_class(2, 0)

union_vals = [n for n in range(LO, HI) if n in union_sieve]
inter_vals = [n for n in range(LO, HI) if n in inter_sieve]
comp_vals = [n for n in range(LO, HI) if n in comp_sieve]

# Verify sieve() equals the union of residual classes over [0, 24).
assert sieve_list == union_vals
assert inter_vals == [0, 12]
assert comp_vals == list(range(1, HI, 2))

# Build a 16-step rhythmic mask from the union sieve.
rhythm_steps = [n for n in sieve_list if n < 16]

composition = subsequence.Composition(bpm=116, key="C", scale="chromatic", seed=42)


@composition.pattern(channel=PITCH_CHANNEL, beats=4)
def sieve_pitches (p: subsequence.PatternBuilder) -> None:

	"""Cycle through union, intersection, and complement sieves as pitch offsets."""

	phase = p.cycle // 4
	if phase == 0:
		offsets = union_vals
	elif phase == 1:
		offsets = inter_vals
	elif phase == 2:
		offsets = comp_vals
	else:
		offsets = list(reversed(union_vals))

	spacing = 4.0 / len(offsets)
	for i, offset in enumerate(offsets):
		p.note(48 + offset, beat=i * spacing, duration=spacing * 0.85, velocity=84 if i == 0 else 70)


@composition.pattern(channel=RHYTHM_CHANNEL, beats=4)
def sieve_rhythm (p: subsequence.PatternBuilder) -> None:

	"""Use the union sieve modulo 16 as a rhythmic step mask on C2."""

	for step in rhythm_steps:
		p.note(36, beat=step * 0.25, duration=0.2, velocity=78 if step % 4 == 0 else 60)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
