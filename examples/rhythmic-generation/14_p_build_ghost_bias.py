"""Didactic example 14 - p.build_ghost_bias metric probability weights.

Focuses on the static method
``PatternBuilder.build_ghost_bias(grid, bias, beats=4) -> List[float]``:

- Builds and prints all 8 valid named bias tables on ``grid=16, beats=4``:
  ``uniform``, ``offbeat``, ``sixteenths``, ``before``, ``after``,
  ``downbeat``, ``upbeat``, ``e_and_a``.
- Compares ``grid=8, beats=4`` against ``grid=16, beats=4``.
- Feeds ``uniform``, ``offbeat``, and ``before`` tables directly into
  ``p.ghost_fill(..., bias=table)`` under a fixed seed.

Renders 16 bars to ``14_p_build_ghost_bias.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

KICK = 36
SNARE = 38
GRID = 16
SEED = 42

BIAS_NAMES = (
	"uniform",
	"offbeat",
	"sixteenths",
	"before",
	"after",
	"downbeat",
	"upbeat",
	"e_and_a",
)

BIAS_TABLES = {}
for _name in BIAS_NAMES:
	_table = subsequence.PatternBuilder.build_ghost_bias(grid=GRID, bias=_name, beats=4)
	assert len(_table) == GRID
	assert all(0.0 <= w <= 1.0 for w in _table)
	BIAS_TABLES[_name] = _table
	print(f"{_name:10s} (grid=16): {[round(w, 2) for w in _table]}")

_table_8 = subsequence.PatternBuilder.build_ghost_bias(grid=8, bias="offbeat", beats=4)
assert len(_table_8) == 8
assert all(0.0 <= w <= 1.0 for w in _table_8)
print(f"{'offbeat':10s} (grid= 8): {[round(w, 2) for w in _table_8]}")

composition = subsequence.Composition(bpm=112, key="C", scale="minor", seed=SEED)


@composition.pattern(channel=10, beats=4)
def build_ghost_bias_study (p: subsequence.PatternBuilder) -> None:

	"""Feed uniform, offbeat, and before bias tables into seeded ghost_fill."""

	phase = p.cycle % 4
	p.hit_steps(KICK, [0, 8], velocity=116, duration=0.12)
	p.hit_steps(SNARE, [4, 12], velocity=112, duration=0.12)

	if phase == 0:
		table = BIAS_TABLES["uniform"]

	elif phase == 1:
		table = BIAS_TABLES["offbeat"]

	elif phase == 2:
		table = BIAS_TABLES["before"]

	else:
		table = BIAS_TABLES["e_and_a"]

	p.ghost_fill(SNARE, density=0.45, velocity=38, bias=table, no_overlap=True, grid=GRID, duration=0.08, seed=SEED)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
