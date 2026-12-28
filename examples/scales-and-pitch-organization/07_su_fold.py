"""Didactic example 07 - su.fold modulo wrap vs triangular reflect.

Focuses exclusively on ``subsequence.sequence_utils.fold()`` and its
parameters:

- ``sequence``: Input ``Sequence[int]`` of values (here spanning below,
  inside, on both boundaries, and multiple range widths beyond both edges).
- ``low``: Lower bound integer.
- ``high``: Upper bound integer (must satisfy ``high > low`` or raises
  ``ValueError``).
- ``mode``: Folding strategy - ``"wrap"`` (default) or ``"reflect"`` (unknown
  mode raises ``ValueError``).

Critical range asymmetry:
- ``mode="wrap"`` returns the **half-open** interval ``[low, high)``:
  ``high`` is excluded and wraps to ``low`` (e.g. ``12 -> 0`` for ``(0, 12)``).
- ``mode="reflect"`` returns the **closed** interval ``[low, high]``:
  ``high`` is reachable (e.g. ``12 -> 12`` for ``(0, 12)``).

Renders 16 bars to ``07_su_fold.mid``.
"""

import pathlib

import subsequence
from subsequence import sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

FOLD_CHANNEL = 1
BOUNDARY_CHANNEL = 2

INPUT_VALUES = [-15, -1, 0, 11, 12, 13, 27]
LOW = 0
HIGH = 12
BASE_PITCH = 60

wrapped = su.fold(INPUT_VALUES, low=LOW, high=HIGH, mode="wrap")
reflected = su.fold(INPUT_VALUES, low=LOW, high=HIGH, mode="reflect")

# Verify half-open [low, high) for wrap vs closed [low, high] for reflect.
assert all(LOW <= v < HIGH for v in wrapped)
assert all(LOW <= v <= HIGH for v in reflected)
# Critical asymmetry on the upper boundary (12):
assert wrapped[INPUT_VALUES.index(12)] == 0
assert reflected[INPUT_VALUES.index(12)] == 12

# Verify error handling.
for bad_args in [
	(INPUT_VALUES, 12, 12, "wrap"),
	(INPUT_VALUES, 12, 0, "wrap"),
	(INPUT_VALUES, 0, 12, "unknown"),
]:
	try:
		su.fold(bad_args[0], low=bad_args[1], high=bad_args[2], mode=bad_args[3])
	except ValueError:
		pass
	else:
		raise AssertionError(f"Expected ValueError for {bad_args}")

composition = subsequence.Composition(bpm=112, key="C", scale="chromatic", seed=42)


@composition.pattern(channel=FOLD_CHANNEL, beats=4)
def folded_line (p: subsequence.PatternBuilder) -> None:

	"""Play wrapped values (bars 1-8) and reflected values (bars 9-16)."""

	values = wrapped if p.cycle < 8 else reflected
	spacing = 4.0 / len(values)
	for i, val in enumerate(values):
		p.note(BASE_PITCH + val, beat=i * spacing, duration=spacing * 0.85, velocity=86 if val in (LOW, HIGH) else 72)


@composition.pattern(channel=BOUNDARY_CHANNEL, beats=4)
def octave_frame (p: subsequence.PatternBuilder) -> None:

	"""Sound subtle C4 and C5 markers framing the [0, 12] folding span."""

	p.note(BASE_PITCH + LOW, beat=0.0, duration=3.5, velocity=46)
	p.note(BASE_PITCH + HIGH, beat=0.0, duration=3.5, velocity=46)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
