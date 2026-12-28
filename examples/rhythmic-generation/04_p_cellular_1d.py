"""Didactic example 04 - p.cellular_1d elementary Wolfram cellular automata.

Focuses on ``PatternBuilder.cellular_1d()`` on a 16-cell grid:

- ``pitch``: Drum MIDI note (kick ``36``, snare ``38``, hi-hat ``42``).
- ``rule``: Elementary Wolfram CA rule number (contrasting chaotic Rule ``30``
  against fractal/Sierpinski Rule ``90``).
- ``generation``: Fixed generation index (``generation=2``) vs advancing
  ``generation=None`` (tracks ``p.cycle`` across bars).
- ``velocity``: Fixed ``int`` velocity (default ``60``).
- ``duration``: Gate length in beats (default ``0.1``).
- ``no_overlap``: When ``True``, skips steps where the same pitch already
  exists (tested against a preplaced anchor on step ``0``).
- ``probability``: Per-step trigger probability (``1.0`` vs ``0.7``).
- ``seed`` and ``rng``: Held fixed when comparing rules or generations.

Renders 16 bars to ``04_p_cellular_1d.mid``.
"""

import pathlib
import random

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

KICK = 36
SNARE = 38
HAT = 42
GRID = 16
SEED = 42

composition = subsequence.Composition(bpm=120, key="C", scale="minor", seed=SEED)


def _ca_steps (rule: int, generation: int, seed: int = SEED) -> list[int]:

	"""Return step indices emitted by cellular_1d for a given rule and generation."""

	pat = subsequence.pattern.Pattern(channel=9, length=4)
	probe = subsequence.PatternBuilder(pat, cycle=0, default_grid=GRID, rng=random.Random(seed))
	probe.cellular_1d(SNARE, rule=rule, generation=generation, velocity=80, duration=0.1, seed=seed)
	return [int(round((pulse / pat.pulses_per_beat) * GRID / 4.0)) for pulse in sorted(pat.steps)]


_r30 = _ca_steps(rule=30, generation=2)
_r90 = _ca_steps(rule=90, generation=2)
assert _r30 != _r90
assert len(_r30) > 0 and len(_r90) > 0


@composition.pattern(channel=10, beats=4)
def cellular_1d_study (p: subsequence.PatternBuilder) -> None:

	"""Compare Rule 30 vs Rule 90, fixed vs advancing generation, probability, and no_overlap."""

	phase = p.cycle % 4
	p.hit_steps(KICK, [0], velocity=115, duration=0.1)

	if phase == 0:
		# Rule 30 (chaotic), fixed generation=2.
		p.cellular_1d(SNARE, rule=30, generation=2, velocity=84, duration=0.1, probability=1.0, seed=SEED)

	elif phase == 1:
		# Rule 90 (fractal / Sierpinski), fixed generation=2.
		p.cellular_1d(SNARE, rule=90, generation=2, velocity=84, duration=0.1, probability=1.0, seed=SEED)

	elif phase == 2:
		# Rule 30, advancing generation=None (tracks p.cycle) with probability=0.7.
		p.cellular_1d(HAT, rule=30, generation=None, velocity=74, duration=0.08, probability=0.7, seed=SEED)

	else:
		# no_overlap=True against preplaced anchor on step 0.
		p.cellular_1d(KICK, rule=90, generation=None, velocity=96, duration=0.1, no_overlap=True, seed=SEED)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
