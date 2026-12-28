"""Didactic example 04 - Fine-grained MelodicState methods and pool control.

Focuses exclusively on ``MelodicState`` imperative methods:

- ``configure_defaults(key, mode)``: Syncs a state created without explicit
  key/mode to the builder's active key and scale (and becomes a no-op once
  ``set_pool()`` has locked an explicit custom pool).
- ``record(pitch)``: Explicitly appends chosen or structural MIDI notes into
  the 4-note NIR ``history`` so subsequent draws react to forced leaps or pins.
- ``choose_next(chord_tones, rng, beat, position, contour_target)``: Evaluates
  all candidates in the active pitch pool against history, chord tones, beat,
  and optional normalised contour target, returning a MIDI pitch or ``None``.
- ``clone()``: Produces an independent copy of settings, factors, pool, and
  history so a branching voice can diverge without mutating the source state.
- ``set_pool(pitches)``: Replaces the scale-derived pool with an explicit
  custom MIDI pitch collection, updating ``low``/``high`` to the pool's span
  while keeping the state's tonic pitch class for NIR Rule C closure.

Renders 16 bars to ``04_melodic_state_methods.mid``.
"""

import pathlib
import random

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

PRIMARY_CHANNEL = 1
CLONED_POOL_CHANNEL = 2

composition = subsequence.Composition(bpm=114, key="C", scale="dorian", seed=55)
composition.harmony(style="dorian_minor", cycle_beats=4, key_pull=0.3)

# Bare state (key=None, mode=None) - configured dynamically via configure_defaults().
primary_state = subsequence.MelodicState(
	low=60,
	high=79,
	nir_strength=0.85,
	chord_weight=0.5,
	rest_probability=0.1,
	pitch_diversity=0.4,
	tessitura_strength=0.5,
)

# Dedicated deterministic random streams for manual choose_next() stepping.
primary_rng = random.Random(401)
branch_rng = random.Random(902)

# Non-diatonic quartal/suspended pitch collection for set_pool() demonstration.
QUARTAL_POOL = [53, 58, 60, 65, 67, 72, 74, 79]


@composition.pattern(channel=PRIMARY_CHANNEL, beats=4)
def manual_decision_line (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Drive MelodicState manually with configure_defaults, record, and choose_next."""

	# 1. Adopt the composition's key ("C") and scale ("dorian").
	primary_state.configure_defaults(p.key, p.scale)

	# 2. On beats 0.0 and 0.5, force an upward ninth leap (C4 -> D5) via record() so
	#    NIR Rule A (gap-fill reversal) biases subsequent chosen notes downward.
	p.note(pitch=60, beat=0.0, velocity=96, duration=0.4)
	primary_state.record(60)

	p.note(pitch=74, beat=0.5, velocity=102, duration=0.4)
	primary_state.record(74)

	# 3. Walk the remaining 6 eighth-note slots using choose_next() with full context.
	tones = chord.tones(root=60, count=4)
	remaining_beats = [1.0, 1.5, 2.0, 2.5, 3.0, 3.5]

	for idx, beat in enumerate(remaining_beats):
		pos = idx / (len(remaining_beats) - 1)
		target_height = 0.75 - 0.55 * pos
		chosen = primary_state.choose_next(
			chord_tones=tones,
			rng=primary_rng,
			beat=beat,
			position=pos,
			contour_target=target_height,
		)

		if chosen is not None:
			p.note(pitch=chosen, beat=beat, velocity=84, duration=0.35)


@composition.pattern(channel=CLONED_POOL_CHANNEL, beats=4)
def cloned_custom_pool_line (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Clone primary_state each cycle and swap in QUARTAL_POOL on odd cycles (bars 2, 4, ...)."""

	saved_history = list(primary_state.history)

	# 4. clone() snapshots primary_state's live history and dials without mutating it.
	branch_state = primary_state.clone()
	branch_state.rest_probability = 0.0

	# 5. On odd 0-based cycles (bars 2, 4, ...), set_pool() replaces the diatonic pool;
	#    configure_defaults() afterwards is a no-op because explicit pools always win.
	if p.cycle % 2 == 1:
		branch_state.set_pool(QUARTAL_POOL)
		branch_state.configure_defaults("F#", "ionian")
		assert branch_state._pitch_pool == QUARTAL_POOL

	tones = chord.tones(root=60, count=4)

	for step in range(4):
		beat = step * 1.0
		chosen = branch_state.choose_next(chord_tones=tones, rng=branch_rng, beat=beat)

		if chosen is not None:
			p.note(pitch=chosen - 12, beat=beat, velocity=76, duration=0.8)

	# Walking branch_state never alters primary_state's history.
	assert primary_state.history == saved_history


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
