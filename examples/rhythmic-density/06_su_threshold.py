"""Didactic example 06 - su.threshold deterministic strict density gate.

Focuses exclusively on ``subsequence.sequence_utils.threshold()`` and both of
its parameters:

- ``sequence``: A per-step list of floats (e.g. a density profile in
  ``[0, 1]``). An empty sequence yields ``[]``.
- ``cutoff``: The exclusive threshold (default ``0.5``). Steps where
  ``sequence[i] > cutoff`` (strict) emit ``1``; steps at or below emit ``0``.

Deterministic counterpart to ``probability_gate()`` / ``density_to_steps()``.
Pair with ``su.sequence_to_indices()`` to convert the binary ``0/1`` output
into firing step indices.

Renders 16 bars to ``06_su_threshold.mid``.
"""

import pathlib

import subsequence

su = subsequence.sequence_utils

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LOW_CUTOFF_CHANNEL = 1
HIGH_CUTOFF_CHANNEL = 2

RAMP = [0.0, 0.25, 0.5, 0.75, 1.0]

# Verify strict '>' inequality and empty-input handling.
gate_025 = su.threshold(RAMP, cutoff=0.25)
gate_050 = su.threshold(RAMP, cutoff=0.5)
indices_025 = su.sequence_to_indices(gate_025)
indices_050 = su.sequence_to_indices(gate_050)

assert gate_025 == [0, 0, 1, 1, 1]
assert gate_050 == [0, 0, 0, 1, 1]
assert indices_025 == [2, 3, 4]
assert indices_050 == [3, 4]
assert su.threshold([], cutoff=0.5) == []

print(f"ramp        -> {RAMP}")
print(f"cutoff=0.25 -> gate={gate_025} indices={indices_025}")
print(f"cutoff=0.50 -> gate={gate_050} indices={indices_050}")

# Tile the 5-step ramp across 16 steps for rhythmic playback.
BAR_RAMP = (RAMP * 4)[:16]
LOW_STEPS = su.sequence_to_indices(su.threshold(BAR_RAMP, cutoff=0.25))
HIGH_STEPS = su.sequence_to_indices(su.threshold(BAR_RAMP, cutoff=0.5))

composition = subsequence.Composition(bpm=114, key="G", scale="major", seed=42)


@composition.pattern(channel=LOW_CUTOFF_CHANNEL, beats=4)
def low_cutoff_part (p: subsequence.PatternBuilder) -> None:

	"""Gate the tiled ramp at cutoff=0.25 (fires on 0.5, 0.75, and 1.0)."""

	p.sequence(steps=LOW_STEPS, pitches=67, velocities=78)


@composition.pattern(channel=HIGH_CUTOFF_CHANNEL, beats=4)
def high_cutoff_part (p: subsequence.PatternBuilder) -> None:

	"""Gate the tiled ramp at cutoff=0.5 (fires only on 0.75 and 1.0)."""

	p.sequence(steps=HIGH_STEPS, pitches=74, velocities=92)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
