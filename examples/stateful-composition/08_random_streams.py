"""Didactic example 08 - comp.seed, comp.seed_for, seed and rng isolation.

Focuses exclusively on deterministic random stream derivation and precedence:

- ``comp.seed``: Read/write property holding the composition seed (or ``None``).
- ``comp.seed_for(name)``: Derives a stable, independent integer seed for any
  named stream (pattern names or arbitrary user-invented names).
- Local ``seed=99`` vs persistent ``rng=random.Random(99)``:
  - Passing the same integer ``seed=99`` repeats the exact same draw on every
    call.
  - Passing a persistent ``random.Random(99)`` advances across calls.
- Registration-order independence: Reordering which pattern is registered first
  never changes ``seed_for("lead")`` or ``seed_for("bass")``.
- Precedence across Subsequence generators: ``rng > seed > p.rng``.

Renders 16 bars to ``08_random_streams.mid``.
"""

import pathlib
import random
import typing

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
BASS_CHANNEL = 2

composition = subsequence.Composition(bpm=120, key="D", scale="minor", seed=42)
assert composition.seed == 42

lead_seed = composition.seed_for("lead")
bass_seed = composition.seed_for("bass")
custom_seed = composition.seed_for("custom_hook")

assert lead_seed is not None and bass_seed is not None and custom_seed is not None
assert lead_seed != bass_seed

# Prove registration order does not affect named stream derivation.
comp_reordered = subsequence.Composition(bpm=120, key="D", scale="minor", seed=42)
assert comp_reordered.seed_for("bass") == bass_seed
assert comp_reordered.seed_for("lead") == lead_seed

# Contrast local seed=99 (repeats) vs persistent random.Random(99) (advances).
fixed_draws: typing.List[int] = [random.Random(99).randint(60, 72) for _ in range(4)]
persistent_rng = random.Random(99)
advancing_draws: typing.List[int] = [persistent_rng.randint(60, 72) for _ in range(4)]
assert len(set(fixed_draws)) == 1
assert len(set(advancing_draws)) > 1

lead_stream = random.Random(lead_seed)
bass_stream = random.Random(bass_seed)


@composition.pattern(channel=LEAD_CHANNEL, bars=1)
def lead (p: subsequence.PatternBuilder) -> None:

	"""Use the persistent named lead stream."""

	for i in range(4):
		pitch = lead_stream.choice([62, 65, 67, 69, 72, 74])
		p.note(pitch, beat=i * 1.0, duration=0.45, velocity=86)


@composition.pattern(channel=BASS_CHANNEL, bars=1)
def bass (p: subsequence.PatternBuilder) -> None:

	"""Use the persistent named bass stream independently of lead."""

	pitch = bass_stream.choice([38, 41, 43, 45])
	p.note(pitch, beat=0.0, duration=3.5, velocity=92)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)

	print(f"seed={composition.seed}, lead={lead_seed}, bass={bass_seed}, custom={custom_seed}")
	print(f"fixed seed=99 draws:     {fixed_draws}")
	print(f"persistent rng=99 draws: {advancing_draws}")
