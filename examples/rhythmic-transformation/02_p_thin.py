"""Didactic example 02 - p.thin metric-position note removal.

Focuses exclusively on ``PatternBuilder.thin()`` and its parameters:

- ``pitch``: Drum name or MIDI note number to target (``"closed_hat"`` here,
  leaving kick untouched); ``None`` thins all pitches.
- ``strategy``: Named thinning strategy (``"strength"``, ``"offbeat"``,
  ``"sixteenths"``, ``"e_and_a"``) or a custom ``List[float]`` of per-step
  drop priorities matching ``grid`` (``0.0`` = never drop, ``1.0`` = always
  eligible).
- ``amount``: Overall thinning depth (``0.0`` removes nothing, ``0.5`` removes
  half of eligible positions, ``1.0`` removes every eligible position).
- ``grid``: Step grid size (defaults to the pattern's ``default_grid``).
- ``seed`` and ``rng``: Determinism controls for probabilistic thinning.

Note: ``thin()`` is the musical inverse of ``ghost_fill()`` - positions a
named strategy keeps are never removed even at ``amount=1.0``.

Renders 16 bars to ``02_p_thin.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

DRUM_CHANNEL = 10
DRUM_MAP = {"kick": 36, "snare": 38, "closed_hat": 42}

CUSTOM_PRIORITIES = [
	0.0, 1.0, 0.5, 1.0,
	0.0, 1.0, 0.5, 1.0,
	0.0, 1.0, 0.5, 1.0,
	0.0, 1.0, 0.5, 1.0,
]

composition = subsequence.Composition(bpm=120, key="C", scale="minor", seed=42)


def _base_pattern (p: subsequence.PatternBuilder) -> None:

	"""Place four-on-the-floor kick and a full 16-step closed hi-hat."""

	p.hit_steps("kick", [0, 4, 8, 12], velocity=100, duration=0.25, grid=16)
	p.hit_steps("closed_hat", list(range(16)), velocity=74, duration=0.125, grid=16)


def _hat_steps (p: subsequence.PatternBuilder, midi_pitch: int) -> list:

	"""Return surviving step indices (0..15) for one pitch."""

	steps = []
	for pulse, step in sorted(p._pattern.steps.items()):
		if any(note.pitch == midi_pitch for note in step.notes):
			steps.append(round(pulse / (p._pattern.pulses_per_beat / 4)))
	return steps


def _verify_contracts () -> None:

	"""Assert kick protection, kept-position invariants, and amount sweep."""

	hat_midi = DRUM_MAP["closed_hat"]
	kick_midi = DRUM_MAP["kick"]

	def thinned (strategy, amount: float, seed: int = 11) -> subsequence.PatternBuilder:

		b = subsequence.PatternBuilder(
			subsequence.pattern.Pattern(channel=DRUM_CHANNEL, length=4.0),
			cycle=0,
			drum_note_map=DRUM_MAP,
		)
		_base_pattern(b)
		b.thin(pitch="closed_hat", strategy=strategy, amount=amount, grid=16, seed=seed)
		return b

	# Kick is never removed regardless of strategy or amount.
	for strat in ("strength", "offbeat", "sixteenths", "e_and_a", CUSTOM_PRIORITIES):
		b = thinned(strat, amount=1.0)
		assert _hat_steps(b, kick_midi) == [0, 4, 8, 12]

	# At amount=1.0, named strategies never remove their kept positions.
	assert _hat_steps(thinned("e_and_a", 1.0), hat_midi) == [0, 4, 8, 12]
	assert _hat_steps(thinned("sixteenths", 1.0), hat_midi) == [0, 2, 4, 6, 8, 10, 12, 14]
	assert _hat_steps(thinned("offbeat", 1.0), hat_midi) == [0, 4, 8, 12] or all(
		s % 4 != 2 for s in _hat_steps(thinned("offbeat", 1.0), hat_midi)
	)
	custom_kept = _hat_steps(thinned(CUSTOM_PRIORITIES, 1.0), hat_midi)
	assert all(s in custom_kept for s in [0, 4, 8, 12])
	assert all(s % 2 == 0 for s in custom_kept)

	# Amount sweep: 0.0 keeps all 16, 0.5 removes some, 1.0 removes most/all eligible.
	full = _hat_steps(thinned("e_and_a", 0.0), hat_midi)
	mid = _hat_steps(thinned("e_and_a", 0.5), hat_midi)
	end = _hat_steps(thinned("e_and_a", 1.0), hat_midi)
	assert len(full) == 16
	assert len(end) <= len(mid) <= len(full)


_verify_contracts()


@composition.pattern(channel=DRUM_CHANNEL, beats=4, drum_note_map=DRUM_MAP)
def thin_showcase (p: subsequence.PatternBuilder) -> None:

	"""Compare strategies at amount=0.6, then sweep amount on the same grid."""

	_base_pattern(p)
	phase = p.cycle % 8

	if phase == 0:
		p.thin(pitch="closed_hat", strategy="strength", amount=0.6, grid=16, seed=11)
	elif phase == 1:
		p.thin(pitch="closed_hat", strategy="offbeat", amount=0.6, grid=16, seed=11)
	elif phase == 2:
		p.thin(pitch="closed_hat", strategy="sixteenths", amount=0.6, grid=16, seed=11)
	elif phase == 3:
		p.thin(pitch="closed_hat", strategy="e_and_a", amount=0.6, grid=16, seed=11)
	elif phase == 4:
		p.thin(pitch="closed_hat", strategy=CUSTOM_PRIORITIES, amount=0.6, grid=16, seed=11)
	elif phase == 5:
		p.thin(pitch="closed_hat", strategy="strength", amount=0.0, grid=16, seed=11)
	elif phase == 6:
		p.thin(pitch="closed_hat", strategy="strength", amount=0.5, grid=16, seed=11)
	else:
		p.thin(pitch="closed_hat", strategy="strength", amount=1.0, grid=16, seed=11)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
