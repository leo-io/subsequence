"""Didactic example 10 - comp.lock and comp.unlock stream pinning.

Focuses exclusively on ``composition.lock(name)`` and
``composition.unlock(name)``:

- ``comp.lock(name)``: Pins ``name``'s effective seed across rebuilds so
  repeated cycles realise identically. Calling ``comp.reroll(name)`` while
  locked prints a refusal message and leaves the seed unchanged (it does NOT
  raise).
- ``comp.unlock(name)``: Releases the lock so ``comp.reroll(name)`` updates
  the effective seed normally again.

Registers ``"locked_part"`` and ``"free_part"`` with stochastic builds, locks
``"locked_part"``, verifies identical cycle realisation while ``"free_part"``
varies, attempts a refused ``reroll("locked_part")``, unlocks it, and then
rerolls it successfully.

Renders 16 bars to ``10_lock_unlock.mid``.
"""

import pathlib
import typing

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LOCKED_CHANNEL = 1
FREE_CHANNEL = 2

locked_cycles: typing.List[typing.Tuple[int, ...]] = []
free_cycles: typing.List[typing.Tuple[int, ...]] = []

composition = subsequence.Composition(bpm=120, key="F", scale="minor", seed=42)

# Capture initial seed for locked_part, then lock it.
composition.lock("locked_part")
locked_seed_before = composition.seed_for("locked_part")
assert locked_seed_before is not None

# Calling reroll() on a locked stream prints a refusal and does NOT raise or change the seed.
composition.reroll("locked_part")
assert composition.seed_for("locked_part") == locked_seed_before

@composition.pattern(channel=LOCKED_CHANNEL, bars=1)
def locked_part (p: subsequence.PatternBuilder) -> None:

	"""Draw from the pattern stream, which lock resets each cycle."""

	pitches = tuple(p.rng.choice([65, 68, 70, 72, 75]) for _ in range(4))
	locked_cycles.append(pitches)
	for i, pitch in enumerate(pitches):
		p.note(pitch, beat=i * 1.0, duration=0.5, velocity=86)


@composition.pattern(channel=FREE_CHANNEL, bars=1)
def free_part (p: subsequence.PatternBuilder) -> None:

	"""Advance freely across cycles."""

	pitches = tuple(p.rng.choice([41, 44, 46, 48, 51]) for _ in range(2))
	free_cycles.append(pitches)
	for i, pitch in enumerate(pitches):
		p.note(pitch, beat=i * 2.0, duration=1.5, velocity=90)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)

	# Every cycle of locked_part is identical while free_part varies across cycles.
	assert len(set(locked_cycles)) == 1, f"locked_part varied: {locked_cycles}"
	assert len(set(free_cycles)) > 1, f"free_part did not vary: {free_cycles}"

	# Unlock and reroll now succeeds and changes the effective seed.
	composition.unlock("locked_part")
	composition.reroll("locked_part")
	locked_seed_after = composition.seed_for("locked_part")
	assert locked_seed_after != locked_seed_before

	print(f"locked_part cycle (all 16 identical): {locked_cycles[0]}")
	print(f"free_part unique cycles: {len(set(free_cycles))} / {len(free_cycles)}")
	print(f"locked_part seed after unlock+reroll: {locked_seed_before} -> {locked_seed_after}")
