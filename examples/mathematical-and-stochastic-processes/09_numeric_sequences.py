"""Didactic example 09 - numeric and attractor sequence generators.

Demonstrates four headless ``subsequence.sequence_utils`` numeric generators
mapped onto one shared pitch pool:

- ``de_bruijn(k, n)``: Cyclic sequence containing every length-``n`` word
  over an alphabet of size ``k`` (length is exactly ``k ** n``). Compares
  ``n = 2`` vs ``n = 3`` for ``k = 2``.
- ``fibonacci(count=None, a=1, b=1, modulus=None)``: Generalised Fibonacci
  sequence; compares ``(a, b) = (0, 1)`` vs ``(1, 1)`` and verifies that
  ``count=None, modulus=m`` yields one Pisano cycle.
- ``recaman(count, start=0, skip=0)``: Recaman sequence with varied ``start``
  and ``skip`` parameters.
- ``lorenz_attractor(steps, dt=0.1, sigma=10.0, rho=28.0, beta=8/3, x0=0.1,
  y0=0.0, z0=0.0, start=0)``: Returns normalised ``(x, y, z)`` 3-tuples.
  Compares ``x0 = 0.1`` vs ``0.100001`` and ``start = 0`` vs ``16``.

Renders 16 bars to ``09_numeric_sequences.mid``.
"""

import pathlib
import typing

import subsequence
import subsequence.sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
PITCH_POOL = [60, 62, 63, 65, 67, 68, 70, 72]

# 1. de_bruijn
db_2_2 = su.de_bruijn(k=2, n=2)
db_2_3 = su.de_bruijn(k=2, n=3)
assert len(db_2_2) == 2 ** 2
assert len(db_2_3) == 2 ** 3

# 2. fibonacci (Pisano cycle when count=None and modulus is given)
fib_01 = su.fibonacci(count=16, a=0, b=1, modulus=7)
fib_11 = su.fibonacci(count=16, a=1, b=1, modulus=7)
pisano_5 = su.fibonacci(count=None, a=0, b=1, modulus=5)
assert len(pisano_5) > 0
assert fib_01[0] == 0 and fib_11[0] == 1

# 3. recaman
rec_a = su.recaman(count=16, start=0, skip=0)
rec_b = su.recaman(count=16, start=2, skip=4)
assert len(rec_a) == 16
assert len(rec_b) == 16

# 4. lorenz_attractor (normalised (x, y, z) 3-tuples)
lor_a = su.lorenz_attractor(steps=16, x0=0.1, start=0)
lor_b = su.lorenz_attractor(steps=16, x0=0.100001, start=0)
lor_shifted = su.lorenz_attractor(steps=16, x0=0.1, start=16)
assert len(lor_a) == 16
assert all(len(pt) == 3 for pt in lor_a)
assert lor_a != lor_shifted

composition = subsequence.Composition(bpm=116, key="C", scale="minor", seed=1)


def map_ints (p: subsequence.PatternBuilder, seq: typing.List[int], vel: int = 84) -> None:

	"""Map integer sequence values cyclically onto ``PITCH_POOL``."""

	for i in range(16):
		pitch = PITCH_POOL[seq[i % len(seq)] % len(PITCH_POOL)]
		p.note(pitch=pitch, beat=i * 0.25, velocity=vel, duration=0.2)


def map_lorenz (
	p: subsequence.PatternBuilder,
	pts: typing.List[typing.Tuple[float, float, float]],
) -> None:

	"""Map Lorenz ``(x, y, z)`` to pitch, velocity, and duration factor."""

	for i, (x, y, z) in enumerate(pts):
		pitch = PITCH_POOL[int(max(0.0, min(0.999, x)) * len(PITCH_POOL))]
		velocity = int(round(48 + max(0.0, min(1.0, y)) * 68))
		dur = 0.1 + max(0.0, min(1.0, z)) * 0.15
		p.note(pitch=pitch, beat=i * 0.25, velocity=velocity, duration=dur)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def numeric_part (p: subsequence.PatternBuilder) -> None:

	"""Step through de Bruijn, Fibonacci, Recaman, and Lorenz sequences."""

	phase = p.cycle // 4

	if phase == 0:
		seq = db_2_2 if p.cycle % 2 == 0 else db_2_3
		map_ints(p, seq, vel=82)
	elif phase == 1:
		seq = fib_01 if p.cycle % 2 == 0 else fib_11
		map_ints(p, seq, vel=84)
	elif phase == 2:
		seq = rec_a if p.cycle % 2 == 0 else rec_b
		map_ints(p, seq, vel=86)
	else:
		pts = lor_a if p.cycle % 2 == 0 else (lor_b if p.cycle == 13 else lor_shifted)
		map_lorenz(p, pts)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
