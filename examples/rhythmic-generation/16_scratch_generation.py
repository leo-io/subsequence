"""Example 16 - scoring p.scratch() candidates with placed().

Generates three named ``p.scratch()`` rhythm candidates for a snare layer
using independent deterministic child RNG streams. Each candidate's onset
spacing is scored from ``candidate.placed()`` with
``subsequence.sequence_utils.rhythmic_evenness()``. Only the most even rhythm plays.

Listen for:
- One consistent snare rhythm per bar selected from the three candidates.

Run: ``uv run python examples/rhythmic-generation/16_scratch_generation.py``
Inputs: none.
Expected output: renders 8 bars to ``16_scratch_generation.mid``.
"""

import pathlib
import typing

import subsequence
import subsequence.constants.instruments.gm_drums as gm_drums

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))
SEED = 42
GRID = 16
BARS = 8
CANDIDATE_SPECS: typing.Tuple[typing.Tuple[str, int], ...] = (
	("sparse_a", 5),
	("balanced_b", 6),
	("dense_c", 7),
)


def _score_candidate (builder: subsequence.PatternBuilder, grid: int = GRID) -> float:

	"""Score onset spacing evenness from ``builder.placed()``."""

	pulses_per_step = builder.ppqn * 4.0 / grid
	steps = sorted({round(note.position / pulses_per_step) % grid for note in builder.placed()})
	return float(subsequence.sequence_utils.rhythmic_evenness(steps, grid))


composition = subsequence.Composition(bpm=116, key="C", scale="minor", seed=SEED)


@composition.pattern(channel=10, beats=4, drum_note_map=gm_drums.GM_DRUM_MAP)
def groove (p):

	"""Audition three scratch candidates and play only the winner."""

	p.hit_steps("kick_1", [0, 4, 8, 12], velocity=(96, 108), duration=0.2)
	p.hit_steps("hi_hat_closed", range(0, 16, 2), velocity=(56, 72), duration=0.08)

	candidates = []
	for name, pulses in CANDIDATE_SPECS:
		candidate = p.scratch(name)
		candidate.euclidean("snare_1", pulses, velocity=(78, 96), duration=0.14)
		candidates.append(candidate)

	winner = max(candidates, key=_score_candidate)
	p.motif(winner.capture(0.0, 4.0))


if __name__ == "__main__":

	composition.render(bars=BARS, filename=OUTPUT_MIDI, split_channels=False)
