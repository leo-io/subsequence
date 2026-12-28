"""Didactic example 01 - p.markov first-order probabilistic pitch walk.

Focuses exclusively on ``PatternBuilder.markov()`` over four 4-bar phases with
one fixed ``seed`` and one two-state chain:

- ``transitions``: ``{state: [(next_state, weight), ...]}``. The next state
  depends solely on the current one (first-order Markov property).
  1. Bars 1-4: equal weights ``[("B", 1), ("A", 1)]`` with ``start="A"``.
  2. Bars 5-8: skewed weights ``[("B", 4), ("A", 1)]`` for state ``"A"``, with
     identical ``start`` and ``pitch_map`` - only the weights vary.
- ``pitch_map``: Maps each state name to an absolute MIDI pitch. States absent
  from the map are still walked but silently skipped (a rest on that step).
  Bars 9-12 keep the skewed transitions and ``start`` but remap the same
  states to new MIDI pitches.
- ``start``: Explicit ``"A"`` in phases 1-3. Bars 13-16 use ``start=None``,
  which falls back to the first key of ``transitions`` (``"A"``).
- ``spacing``: Beats between onsets, positive only. Bars 1-12 use ``0.5``;
  bars 13-16 halve it to ``0.25``.
- ``velocity`` and ``duration``: Fixed velocity and gate length in beats.
- ``seed`` / ``rng`` precedence is ``rng > seed > p.rng``. Every call here
  passes the same ``seed=21``, so each bar of a phase repeats the same walk.
  A call with an explicit ``random.Random`` shows ``rng`` winning over ``seed``.
- ``ValueError`` contracts: empty ``transitions``, empty ``pitch_map`` and
  ``spacing <= 0`` are checked on the first bar.

Renders 16 bars to ``01_p_markov.mid``.
"""

import pathlib
import random
import typing
import warnings

import subsequence
import subsequence.pattern
import subsequence.pattern_builder

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
SEED = 21

composition = subsequence.Composition(bpm=108, key="C", scale="minor", seed=SEED)

# "A" is deliberately the first key, so start=None resolves to "A".
EQUAL_TRANSITIONS = {"A": [("B", 1), ("A", 1)], "B": [("A", 1), ("B", 1)]}
SKEWED_TRANSITIONS = {"A": [("B", 4), ("A", 1)], "B": [("A", 4), ("B", 1)]}
PITCH_MAP = {"A": 60, "B": 67}
REMAPPED_PITCH_MAP = {"A": 63, "B": 70}

assert next(iter(EQUAL_TRANSITIONS)) == "A"
assert next(iter(SKEWED_TRANSITIONS)) == "A"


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

	"""Walk the same chain through four phases, varying one thing at a time."""

	phase = (p.cycle // 4) % 4

	if phase == 0:
		# Equal weights, explicit start.
		p.markov(EQUAL_TRANSITIONS, PITCH_MAP, velocity=88, duration=0.4, spacing=0.5, start="A", seed=SEED)

	elif phase == 1:
		# Skewed weights favour alternation A-B-A-B; same start and pitch_map.
		p.markov(SKEWED_TRANSITIONS, PITCH_MAP, velocity=88, duration=0.4, spacing=0.5, start="A", seed=SEED)

	elif phase == 2:
		# Same transitions, new MIDI pitches (a minor third higher).
		p.markov(SKEWED_TRANSITIONS, REMAPPED_PITCH_MAP, velocity=88, duration=0.4, spacing=0.5, start="A", seed=SEED)

	else:
		# Halved spacing, start=None -> first key of transitions ("A").
		p.markov(SKEWED_TRANSITIONS, REMAPPED_PITCH_MAP, velocity=88, duration=0.2, spacing=0.25, start=None, seed=SEED)


def _check_contracts () -> None:

	"""Assert the documented markov() invariants on detached bars."""

	for kwargs in (
		dict(transitions={}, pitch_map=PITCH_MAP),
		dict(transitions=EQUAL_TRANSITIONS, pitch_map={}),
		dict(transitions=EQUAL_TRANSITIONS, pitch_map=PITCH_MAP, spacing=0.0),
	):
		try:
			_bar()[1].markov(**kwargs)  # type: ignore[arg-type]
		except ValueError:
			continue
		raise AssertionError(f"markov() accepted {sorted(kwargs)}")

	# Explicit start="A" opens on A (60); start=None opens on the first key (also A).
	explicit, builder = _bar()
	builder.markov(EQUAL_TRANSITIONS, PITCH_MAP, spacing=0.5, start="A", seed=SEED)
	default, builder = _bar()
	builder.markov(EQUAL_TRANSITIONS, PITCH_MAP, spacing=0.5, start=None, seed=SEED)
	assert _notes(explicit) == _notes(default)
	assert _notes(explicit)[0] == (0, 60)
	assert len(_notes(explicit)) == 8

	# Starting at "B" opens on B (67), so start genuinely selects the first state.
	other, builder = _bar()
	builder.markov(EQUAL_TRANSITIONS, PITCH_MAP, spacing=0.5, start="B", seed=SEED)
	assert _notes(other)[0] == (0, 67)

	# Halved spacing doubles the onset count over the same bar.
	fine, builder = _bar()
	builder.markov(EQUAL_TRANSITIONS, PITCH_MAP, spacing=0.25, start="A", seed=SEED)
	assert len(_notes(fine)) == 16

	# Remapping pitches keeps the walk: same state sequence, new MIDI numbers.
	base, builder = _bar()
	builder.markov(SKEWED_TRANSITIONS, PITCH_MAP, spacing=0.5, start="A", seed=SEED)
	remap, builder = _bar()
	builder.markov(SKEWED_TRANSITIONS, REMAPPED_PITCH_MAP, spacing=0.5, start="A", seed=SEED)
	inverse = {PITCH_MAP[k]: REMAPPED_PITCH_MAP[k] for k in PITCH_MAP}
	assert [(t, inverse[p]) for t, p in _notes(base)] == _notes(remap)

	# Skewed weights alternate far more than equal weights under the same seed.
	def flips (pattern: subsequence.pattern.Pattern) -> int:
		pitches = [p for _, p in _notes(pattern)]
		return sum(1 for x, y in zip(pitches, pitches[1:]) if x != y)

	assert flips(base) >= flips(explicit)

	# Unmapped states are walked but silent: map only "A" and the rests appear.
	partial, builder = _bar()
	builder.markov(EQUAL_TRANSITIONS, {"A": 60}, spacing=0.5, start="A", seed=SEED)
	assert len(_notes(partial)) < 8

	# rng wins over seed: a call given both matches the rng-only call.
	with_both, builder = _bar()

	with warnings.catch_warnings():
		warnings.simplefilter("ignore", UserWarning)
		builder.markov(EQUAL_TRANSITIONS, PITCH_MAP, spacing=0.25, start="A", seed=1, rng=random.Random(5))

	rng_only, builder = _bar()
	builder.markov(EQUAL_TRANSITIONS, PITCH_MAP, spacing=0.25, start="A", rng=random.Random(5))
	assert _notes(with_both) == _notes(rng_only)


if __name__ == "__main__":

	_check_contracts()

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
	assert pathlib.Path(OUTPUT_MIDI).exists()
