"""Didactic example 09 - comp.reroll independent stream regeneration.

Focuses exclusively on ``composition.reroll(name, seed=None)``:

- ``comp.reroll(name)``: Increments the nonce for ``name``, updates only
  ``name``'s effective seed, prints the new effective seed, and returns
  ``None``.
- ``comp.reroll(name, seed=12345)``: Explicitly sets ``name``'s effective seed
  to ``12345`` so any previously noted variation can be restored
  deterministically.
- Other named streams (such as ``"bass"``) are completely unaffected.

Renders 16 bars to ``09_reroll.mid``.
"""

import pathlib
import random

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
BASS_CHANNEL = 2

composition = subsequence.Composition(bpm=120, key="C", scale="minor", seed=42)

initial_lead_seed = composition.seed_for("lead")
initial_bass_seed = composition.seed_for("bass")
print(f"initial seeds: lead={initial_lead_seed}, bass={initial_bass_seed}")

# Explicit seed override on "lead".
result_override = composition.reroll("lead", seed=12345)
assert result_override is None
assert composition.seed_for("lead") == 12345
assert composition.seed_for("bass") == initial_bass_seed

# Fresh derived nonce on "lead".
result_nonce = composition.reroll("lead")
assert result_nonce is None
nonce_lead_seed = composition.seed_for("lead")
assert nonce_lead_seed is not None and nonce_lead_seed != 12345
assert composition.seed_for("bass") == initial_bass_seed

# Restore explicit seed 12345 deterministically.
composition.reroll("lead", seed=12345)
assert composition.seed_for("lead") == 12345
assert composition.seed_for("bass") == initial_bass_seed

lead_rng = random.Random(composition.seed_for("lead"))
bass_rng = random.Random(composition.seed_for("bass"))


@composition.pattern(channel=LEAD_CHANNEL, bars=1)
def lead (p: subsequence.PatternBuilder) -> None:

	"""Render lead from its rerolled effective seed."""

	for i in range(4):
		p.note(lead_rng.choice([60, 63, 65, 67, 70, 72]), beat=i * 1.0, duration=0.5, velocity=86)


@composition.pattern(channel=BASS_CHANNEL, bars=1)
def bass (p: subsequence.PatternBuilder) -> None:

	"""Render bass from its unchanged effective seed."""

	p.note(bass_rng.choice([36, 39, 41, 43]), beat=0.0, duration=3.5, velocity=92)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
	print(f"final seeds:   lead={composition.seed_for('lead')}, bass={composition.seed_for('bass')}")
