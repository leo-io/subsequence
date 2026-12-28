"""Didactic example 10 - p.seq mini-notation rhythmic sequencing.

Focuses on ``PatternBuilder.seq()`` and all supported mini-notation tokens:

- ``notation``: Space-separated items distributed evenly across the pattern
  length, supporting subdivisions ``[a b]``, rests ``~`` and ``.``, sustain
  ``_`` (extends the previous note's duration), and probabilistic attacks
  ``x?0.6``.
- ``pitch``: Default MIDI note or note name for trigger tokens (``x``). Ignored
  when explicit numeric MIDI pitches are given in ``notation``.
- ``velocity``: Fixed ``int`` velocity (default ``100``).
- ``seed`` and ``rng``: Fixed seed for reproducible ``?p`` probability rolls.

Renders 16 bars to ``10_p_seq.mid``.
"""

import pathlib
import random

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

DEFAULT_PITCH = 60
SEED = 42

composition = subsequence.Composition(bpm=116, key="C", scale="minor", seed=SEED)

# Verify sustain token '_' extends the previous note's duration.
_pat_short = subsequence.pattern.Pattern(channel=0, length=4)
_p_short = subsequence.PatternBuilder(_pat_short, cycle=0, rng=random.Random(SEED))
_p_short.seq("60 ~ ~ ~", velocity=90, seed=SEED)

_pat_sustained = subsequence.pattern.Pattern(channel=0, length=4)
_p_sustained = subsequence.PatternBuilder(_pat_sustained, cycle=0, rng=random.Random(SEED))
_p_sustained.seq("60 _ ~ ~", velocity=90, seed=SEED)

_n_short = [n for step in _pat_short.steps.values() for n in step.notes]
_n_sustained = [n for step in _pat_sustained.steps.values() for n in step.notes]
assert len(_n_short) == 1 and len(_n_sustained) == 1
assert _n_sustained[0].duration > _n_short[0].duration


@composition.pattern(channel=1, beats=4)
def seq_study (p: subsequence.PatternBuilder) -> None:

	"""Exercise numeric MIDI, trigger string, subdivisions, rests, sustain, and ?p."""

	phase = p.cycle % 4

	if phase == 0:
		# Numeric MIDI notation with rest '~' and subdivision '[67 71]'.
		p.seq("60 ~ 64 [67 71]", velocity=96, seed=SEED)

	elif phase == 1:
		# Equivalent trigger notation using default pitch and rest '.'.
		p.seq("x . x [x x]", pitch=DEFAULT_PITCH, velocity=92, seed=SEED)

	elif phase == 2:
		# Sustain '_' extending the preceding note across cells.
		p.seq("60 _ 64 _ 67 [70 72]", velocity=94, seed=SEED)

	else:
		# Probabilistic attacks 'x?0.6' under fixed seed.
		p.seq("x x?0.6 [x x?0.6] . x?0.6 _", pitch=64, velocity=90, seed=SEED)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
