"""Didactic example 06 - su.pink_noise Voss-McCartney 1/f fluctuations.

Focuses exclusively on ``subsequence.sequence_utils.pink_noise()`` and its
three parameters:

- ``steps``: Length of the generated sequence (``64``).
- ``sources``: Number of Voss-McCartney octave sources (``2`` vs ``16``).
- ``seed``: Integer seed for deterministic repeatability (``42`` vs ``99``).

Outputs normalised ``List[float]`` values in ``[0.0, 1.0]``. Four 4-bar
phases (16 bars total, 16 sixteenth-note steps per bar):

- Bars 1-4: ``sources=2, seed=42``.
- Bars 5-8: ``sources=16, seed=42``.
- Bars 9-12: ``sources=16, seed=42`` (exact deterministic repeat).
- Bars 13-16: ``sources=16, seed=99`` (distinct realisation).

Renders 16 bars to ``06_su_pink_noise.mid``.
"""

import pathlib
import typing

import subsequence
import subsequence.sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
STEPS = 64
PITCHES = [60, 62, 63, 65, 67, 70, 72]

seq_s2_42 = su.pink_noise(steps=STEPS, sources=2, seed=42)
seq_s16_42 = su.pink_noise(steps=STEPS, sources=16, seed=42)
seq_s16_42_repeat = su.pink_noise(steps=STEPS, sources=16, seed=42)
seq_s16_99 = su.pink_noise(steps=STEPS, sources=16, seed=99)

assert seq_s16_42 == seq_s16_42_repeat
assert seq_s16_42 != seq_s16_99
for seq in (seq_s2_42, seq_s16_42, seq_s16_99):
	assert len(seq) == STEPS
	assert all(0.0 <= v <= 1.0 for v in seq)

composition = subsequence.Composition(bpm=116, key="C", scale="minor", seed=42)


def place_bar (p: subsequence.PatternBuilder, values: typing.List[float], bar_idx: int) -> None:

	"""Place 16 sixteenth-note attacks from ``values`` sliced by ``bar_idx``."""

	chunk = values[bar_idx * 16:(bar_idx + 1) * 16]
	for i, val in enumerate(chunk):
		clamped = max(0.0, min(1.0, val))
		velocity = int(round(44 + clamped * 76))
		pitch = PITCHES[int(clamped * (len(PITCHES) - 1))]
		p.note(pitch=pitch, beat=i * 0.25, velocity=velocity, duration=0.2)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def pink_noise_part (p: subsequence.PatternBuilder) -> None:

	"""Compare octave source depth (2 vs 16) and seed repeatability (42 vs 99)."""

	phase = p.cycle // 4
	local_bar = p.cycle % 4

	if phase == 0:
		place_bar(p, seq_s2_42, local_bar)
	elif phase in (1, 2):
		place_bar(p, seq_s16_42, local_bar)
	else:
		place_bar(p, seq_s16_99, local_bar)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
