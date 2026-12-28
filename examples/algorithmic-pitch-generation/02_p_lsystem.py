"""Didactic example 02 - p.lsystem string-rewriting pitch generation.

Focuses exclusively on ``PatternBuilder.lsystem()`` over four 4-bar phases
with a fixed ``axiom``, ``pitch_map`` and ``seed``:

- ``pitch_map``: Maps single characters to MIDI pitches (or drum names).
  Unmapped characters (such as ``"B"`` when omitted) remain in the expanded
  string and advance time as silent rests without raising errors.
- ``axiom``: Starting string rewritten across ``generations`` iterations.
- ``rules``: Production rules mapping each symbol to either a deterministic
  replacement string or a weighted list of ``(rhs, weight)`` pairs.
  1. Bars 1-4: deterministic Fibonacci-word rules at ``generations=2`` (bars
     1-2) vs ``generations=4`` (bars 3-4) with ``spacing=None``.
  2. Bars 5-8: changed deterministic rule (bars 5-6) vs a stochastic rule
     ``[("AB", 3), ("BA", 1)]`` under the fixed ``seed`` (bars 7-8).
  3. Bars 9-12: ``offset`` shifted to ``0``, ``3``, and ``p.cycle`` wrapping
     modulo ``len(expanded)``.
  4. Bars 13-16: ``spacing=None`` (entire expanded string fitted across the
     bar) vs fixed ``spacing=0.25`` (constant density, excess symbols
     truncated) with ``offset=p.cycle * 16`` advancing a bar-sized window.
- ``generations``: Rewriting depth; string length grows between depths.
- ``offset``: Starting symbol index into the expanded string, wrapping round.
- ``spacing``: ``None`` auto-fits the full expanded string into the bar; a
  positive float uses fixed beat spacing and truncates excess symbols.
- ``velocity`` and ``duration``: Fixed MIDI velocity and gate length in beats.
- ``seed`` and ``rng``: Precedence is ``rng > seed > p.rng``.

Renders 16 bars to ``02_p_lsystem.mid``.
"""

import pathlib
import random
import typing

import subsequence
import subsequence.pattern
import subsequence.pattern_builder
import subsequence.sequence_utils

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
SEED = 31

composition = subsequence.Composition(bpm=112, key="C", scale="minor", seed=SEED)

AXIOM = "A"
PITCH_MAP: typing.Dict[str, typing.Union[int, str]] = {"A": 60, "B": 67}
PARTIAL_PITCH_MAP: typing.Dict[str, typing.Union[int, str]] = {"A": 60}
DET_RULES: typing.Dict[str, typing.Union[str, typing.List[typing.Tuple[str, float]]]] = {
	"A": "AB",
	"B": "A",
}
ALT_RULES: typing.Dict[str, typing.Union[str, typing.List[typing.Tuple[str, float]]]] = {
	"A": "BA",
	"B": "A",
}
STOCH_RULES: typing.Dict[str, typing.Union[str, typing.List[typing.Tuple[str, float]]]] = {
	"A": [("AB", 3.0), ("BA", 1.0)],
	"B": "A",
}


def _bar (cycle: int = 0) -> typing.Tuple[subsequence.pattern.Pattern, subsequence.pattern_builder.PatternBuilder]:

	"""Return a detached 4-beat pattern and builder for off-line assertions."""

	pattern = subsequence.pattern.Pattern(channel=0, length=4, pulses_per_beat=24)
	builder = subsequence.pattern_builder.PatternBuilder(pattern=pattern, cycle=cycle, default_grid=16, data={})

	return pattern, builder


def _notes (pattern: subsequence.pattern.Pattern) -> typing.List[typing.Tuple[int, int]]:

	"""Return the placed notes as sorted ``(pulse, pitch)`` pairs."""

	return sorted((pulse, note.pitch) for pulse, step in pattern.steps.items() for note in step.notes)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def lead (p: subsequence.PatternBuilder) -> None:

	"""Cycle through generation depth, rule changes, offsets and spacing."""

	phase = (p.cycle // 4) % 4

	if phase == 0:
		# Deterministic rules: generations=2 (bars 1-2) vs generations=4 (bars 3-4).
		gens = 2 if (p.cycle % 4) < 2 else 4
		p.lsystem(PITCH_MAP, AXIOM, DET_RULES, generations=gens, spacing=None, velocity=86, duration=0.25, seed=SEED)

	elif phase == 1:
		# Rule change (bars 5-6) vs stochastic rule (bars 7-8) under the same seed.
		rules = ALT_RULES if (p.cycle % 4) < 2 else STOCH_RULES
		p.lsystem(PITCH_MAP, AXIOM, rules, generations=4, spacing=None, velocity=86, duration=0.25, seed=SEED)

	elif phase == 2:
		# Offset rotation: 0, 3, then p.cycle wrapping modulo len(expanded).
		offsets = (0, 3, p.cycle, p.cycle)
		offset = offsets[p.cycle % 4]
		p.lsystem(PITCH_MAP, AXIOM, DET_RULES, generations=4, offset=offset, spacing=None, velocity=86, duration=0.25, seed=SEED)

	else:
		# spacing=None (bars 13-14) vs fixed spacing=0.25 (bars 15-16) with bar-sized window.
		if (p.cycle % 4) < 2:
			p.lsystem(PITCH_MAP, AXIOM, DET_RULES, generations=6, offset=p.cycle, spacing=None, velocity=86, duration=0.14, seed=SEED)
		else:
			p.lsystem(PITCH_MAP, AXIOM, DET_RULES, generations=6, offset=p.cycle * 16, spacing=0.25, velocity=86, duration=0.18, seed=SEED)


def _check_contracts () -> None:

	"""Assert the documented lsystem() invariants on detached bars."""

	# Expanded string length grows monotonically with generation depth.
	exp2, _ = subsequence.sequence_utils._lsystem_expand_reporting(AXIOM, DET_RULES, generations=2, rng=random.Random(SEED), max_length=1024)
	exp4, _ = subsequence.sequence_utils._lsystem_expand_reporting(AXIOM, DET_RULES, generations=4, rng=random.Random(SEED), max_length=1024)
	assert len(exp2) < len(exp4)

	# spacing=None fits the entire expanded string into the bar.
	p_g2, b_g2 = _bar()
	b_g2.lsystem(PITCH_MAP, AXIOM, DET_RULES, generations=2, spacing=None, seed=SEED)
	p_g4, b_g4 = _bar()
	b_g4.lsystem(PITCH_MAP, AXIOM, DET_RULES, generations=4, spacing=None, seed=SEED)
	assert len(_notes(p_g2)) == len(exp2)
	assert len(_notes(p_g4)) == len(exp4)

	# Unmapped characters are silently skipped, leaving rests.
	p_partial, b_partial = _bar()
	b_partial.lsystem(PARTIAL_PITCH_MAP, AXIOM, DET_RULES, generations=4, spacing=None, seed=SEED)
	assert len(_notes(p_partial)) == exp4.count("A")
	assert len(_notes(p_partial)) < len(exp4)

	# Offset wraps modulo len(expanded).
	p_off0, b_off0 = _bar()
	b_off0.lsystem(PITCH_MAP, AXIOM, DET_RULES, generations=4, offset=0, spacing=None, seed=SEED)
	p_wrap, b_wrap = _bar()
	b_wrap.lsystem(PITCH_MAP, AXIOM, DET_RULES, generations=4, offset=len(exp4), spacing=None, seed=SEED)
	assert _notes(p_off0) == _notes(p_wrap)

	# Fixed spacing=0.25 caps note count at 16 per 4-beat bar.
	p_fixed, b_fixed = _bar()
	b_fixed.lsystem(PITCH_MAP, AXIOM, DET_RULES, generations=6, offset=0, spacing=0.25, seed=SEED)
	assert len(_notes(p_fixed)) == 16

	# Stochastic rule is reproducible under a fixed seed.
	p_s1, b_s1 = _bar()
	b_s1.lsystem(PITCH_MAP, AXIOM, STOCH_RULES, generations=4, spacing=None, seed=SEED)
	p_s2, b_s2 = _bar()
	b_s2.lsystem(PITCH_MAP, AXIOM, STOCH_RULES, generations=4, spacing=None, seed=SEED)
	assert _notes(p_s1) == _notes(p_s2)


if __name__ == "__main__":

	_check_contracts()

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
	assert pathlib.Path(OUTPUT_MIDI).exists()
