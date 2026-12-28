"""Didactic example 08 - symbolic headless sequence generators.

Demonstrates three ``subsequence.sequence_utils`` generators decoupled from
``PatternBuilder`` and mapped onto the same 16-step sixteenth-note grid:

- ``branch_sequence(pitches, depth=2, path=0, mutation=0.0, rng=None)``:
  Recursive branching over ``pitches``; compares ``mutation=0.0`` vs ``0.3``
  along the same ``path``.
- ``lsystem_expand(axiom, rules, generations, rng=None, max_length=None)``:
  Grammar rewriting; compares ``generations=2`` vs ``4`` and verifies the
  ``max_length=32`` safety cap.
- ``self_avoiding_walk(n, low, high, rng, start=None, heard=None)``:
  Register-bounded walk; compares fresh ``heard=None`` vs persistent ``heard``
  memory carried across bars to suppress recent pitch repeats.

Renders 16 bars to ``08_symbolic_sequences.mid``.
"""

import pathlib
import random
import typing

import subsequence
import subsequence.sequence_utils as su

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
SEED = 31
BASE_PITCHES = [60, 62, 63, 65, 67, 70, 72]

# 1. branch_sequence: same path, mutation 0.0 vs 0.3.
branch_clean = su.branch_sequence(BASE_PITCHES, depth=2, path=1, mutation=0.0)
branch_mutated = su.branch_sequence(
	BASE_PITCHES,
	depth=2,
	path=1,
	mutation=0.3,
	rng=random.Random(SEED),
)
assert len(branch_clean) > 0
assert len(branch_mutated) > 0

# 2. lsystem_expand: generations 2 vs 4, plus max_length=32 safety cap.
RULES: typing.Dict[str, typing.Union[str, typing.List[typing.Tuple[str, float]]]] = {
	"A": "AB",
	"B": "CA",
	"C": "BC",
}
lsys_g2 = su.lsystem_expand("A", RULES, generations=2)
lsys_g4 = su.lsystem_expand("A", RULES, generations=4, max_length=32)
assert len(lsys_g4) <= 32
SYMBOL_TO_PITCH: typing.Dict[str, int] = {"A": 60, "B": 63, "C": 67}

# 3. self_avoiding_walk: fresh heard=None vs persistent heard memory.
saw_fresh_a = su.self_avoiding_walk(16, 60, 72, random.Random(SEED), start=64, heard=None)
saw_persistent_heard: typing.List[int] = []
saw_bar1 = su.self_avoiding_walk(8, 60, 72, random.Random(SEED), start=64, heard=saw_persistent_heard)
saw_persistent_heard.extend(saw_bar1)
saw_bar2 = su.self_avoiding_walk(8, 60, 72, random.Random(SEED + 1), start=saw_bar1[-1], heard=saw_persistent_heard)
assert len(saw_fresh_a) == 16
assert len(saw_bar1) == 8
assert len(saw_bar2) == 8
assert len(set(saw_bar1).intersection(set(saw_bar2))) <= len(saw_bar2)

composition = subsequence.Composition(bpm=116, key="C", scale="minor", seed=SEED)


def place_pitches_16 (p: subsequence.PatternBuilder, pitches: typing.List[int], vel: int = 84) -> None:

	"""Map ``pitches`` cyclically onto 16 sixteenth-note positions."""

	for i in range(16):
		pitch = pitches[i % len(pitches)]
		p.note(pitch=pitch, beat=i * 0.25, velocity=vel, duration=0.2)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def symbolic_part (p: subsequence.PatternBuilder) -> None:

	"""Rotate through branch, L-system, and self-avoiding walk phases."""

	phase = p.cycle // 4

	if phase == 0:
		pitches = branch_clean if p.cycle % 2 == 0 else branch_mutated
		place_pitches_16(p, pitches, vel=82)
	elif phase == 1:
		symbols = lsys_g2 if p.cycle % 2 == 0 else lsys_g4
		pitches = [SYMBOL_TO_PITCH.get(ch, 60) for ch in symbols]
		place_pitches_16(p, pitches, vel=86)
	elif phase == 2:
		place_pitches_16(p, saw_fresh_a, vel=84)
	else:
		pitches = saw_bar1 if p.cycle % 2 == 0 else saw_bar2
		place_pitches_16(p, pitches, vel=88)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
