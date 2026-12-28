"""Didactic example 03 - su.offbeatness Toussaint's coprime onset count.

Focuses on ``subsequence.sequence_utils.offbeatness()`` and its parameters:

- ``onsets``: 0-based onset indices (reduced modulo ``grid`` and de-duplicated).
- ``grid``: Total number of pulses in the cycle (here ``16``).

Returns an ``int`` counting how many distinct non-zero onsets land on positions
coprime to ``grid`` (``gcd(i, grid) == 1``). This is Toussaint's
metre-independent measure of off-beatness.

On ``grid=16``:
- ``[0, 4, 8, 12]`` has ``offbeatness == 0`` (every step shares a factor with 16).
- Moving step ``4 -> 5`` gives ``[0, 5, 8, 12]`` with ``offbeatness == 1``
  because ``gcd(5, 16) == 1``.
- ``[1, 3, 5, 7]`` is maximally offbeat for four hits (``offbeatness == 4``).

Renders 8 bars to ``03_su_offbeatness.mid`` (``split_channels=False``).
"""

import pathlib

import subsequence
from subsequence import sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

REFERENCE_CHANNEL = 1
PATTERN_CHANNEL = 2

GRID = 16
on_grid = [0, 4, 8, 12]
one_offbeat = [0, 5, 8, 12]
all_offbeat = [1, 3, 5, 7]

count_on_grid = su.offbeatness(on_grid, GRID)
count_one_offbeat = su.offbeatness(one_offbeat, GRID)
count_all_offbeat = su.offbeatness(all_offbeat, GRID)

assert count_on_grid == 0
assert count_one_offbeat == 1
assert count_all_offbeat == 4

print(f"on_grid     {on_grid}     -> offbeatness = {count_on_grid}")
print(f"one_offbeat {one_offbeat} -> offbeatness = {count_one_offbeat}")
print(f"all_offbeat {all_offbeat}  -> offbeatness = {count_all_offbeat}")

composition = subsequence.Composition(bpm=112, key="C", scale="minor", seed=42)


@composition.pattern(channel=REFERENCE_CHANNEL, beats=4)
def pulse_guide (p: subsequence.PatternBuilder) -> None:

	"""Soft quarter-note pulse marking the even 4-beat grid."""

	for step in on_grid:
		p.note(pitch=42, beat=step * 0.25, velocity=58, duration=0.1)


@composition.pattern(channel=PATTERN_CHANNEL, beats=4)
def offbeat_contrast (p: subsequence.PatternBuilder) -> None:

	"""Step through 0, 1, and 4 coprime onsets across the 8 bars."""

	if p.cycle < 2:
		active = on_grid
		pitch = 60
	elif p.cycle < 5:
		active = one_offbeat
		pitch = 64
	else:
		active = all_offbeat
		pitch = 67

	for step in active:
		p.note(pitch=pitch, beat=step * 0.25, velocity=98, duration=0.2)


if __name__ == "__main__":

	composition.render(bars=8, filename=OUTPUT_MIDI, split_channels=False)
