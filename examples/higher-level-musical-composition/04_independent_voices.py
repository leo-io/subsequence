"""Higher-level musical composition example 04 - independent interacting voices.

Support: **Custom**. No built-in general-purpose counterpoint solver exists in
Subsequence. This example builds a two-voice species-inspired texture using
two separate ``MelodicState`` instances sharing an attack grid via
``p.data["cantus"]``.

Rules enforced when selecting the lower voice against the upper voice:

1. No voice crossing (``bass < cantus``).
2. No direct motion into perfect intervals (``P1``, ``P5``, ``P8`` mod 12).
3. No leaps exceeding an octave (``abs(candidate - last_bass) <= 12``).
4. Emit a rest (``None``) if no candidate satisfies every constraint.

Renders 16 bars to ``04_independent_voices.mid`` and asserts zero crossings
and zero consecutive parallel perfect fifths or octaves.
"""

import pathlib
import random
from typing import List, Optional, Tuple

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

UPPER_CHANNEL = 1
LOWER_CHANNEL = 2

composition = subsequence.Composition(bpm=98, key="D", scale="dorian", seed=4)
composition.harmony(style="dorian_minor", cycle_beats=4, key_pull=0.35)

upper_state = subsequence.MelodicState(
	key="D",
	mode="dorian",
	low=62,
	high=79,
	nir_strength=0.75,
	chord_weight=0.55,
	rest_probability=0.0,
)
lower_state = subsequence.MelodicState(
	key="D",
	mode="dorian",
	low=45,
	high=64,
	nir_strength=0.7,
	chord_weight=0.6,
	rest_probability=0.0,
)

# Recorded pairs across all 16 bars for verification.
recorded_pairs: List[Tuple[int, int]] = []
PERFECT_MOD_12 = {0, 7}
STEPS_PER_BAR = 4
STEP_BEATS = 1.0


def _is_direct_perfect (
	prev_pair: Optional[Tuple[int, int]],
	curr_pair: Tuple[int, int],
) -> bool:

	"""Return True for similar motion into a perfect interval."""

	if prev_pair is None:
		return False

	curr_int = abs(curr_pair[0] - curr_pair[1]) % 12
	if curr_int not in PERFECT_MOD_12:
		return False

	return (curr_pair[0] - prev_pair[0]) * (curr_pair[1] - prev_pair[1]) > 0


@composition.pattern(channel=UPPER_CHANNEL, beats=4)
def cantus_voice (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Upper voice: publishes its 4 quarter-note pitches into p.data['cantus']."""

	pitches: List[int] = []
	active_tones = chord.tones(root=62, count=3)
	rng = random.Random(400 + p.bar)

	for step in range(STEPS_PER_BAR):
		choice = upper_state.choose_next(chord_tones=active_tones, rng=rng, beat=step * STEP_BEATS)
		if choice is None:
			choice = active_tones[0]
		upper_state.record(choice)
		pitches.append(choice)
		p.note(choice, beat=step * STEP_BEATS, velocity=86, duration=0.88)

	p.data["cantus"] = pitches


@composition.pattern(channel=LOWER_CHANNEL, beats=4)
def counter_voice (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Lower voice: filters candidates against crossing, parallels, and octave leaps."""

	cantus: List[int] = p.data.get("cantus", [])
	pool = subsequence.scale_notes("D", "dorian", low=45, high=64)
	prev_pair: Optional[Tuple[int, int]] = p.memory.get("last_pair")
	last_bass: Optional[int] = prev_pair[1] if prev_pair is not None else None
	rng = random.Random(900 + p.bar)

	for step, upper_pitch in enumerate(cantus):
		candidates = [
			n for n in pool
			if n < upper_pitch
			and (last_bass is None or abs(n - last_bass) <= 12)
			and not _is_direct_perfect(prev_pair, (upper_pitch, n))
		]
		if not candidates:
			# Emit rest when no candidate qualifies.
			continue

		lower_state.set_pool(candidates)
		chosen = lower_state.choose_next(
			chord_tones=chord.tones(root=48, count=3),
			rng=rng,
			beat=step * STEP_BEATS,
		)
		if chosen is None:
			chosen = candidates[0]

		lower_state.record(chosen)
		pair = (upper_pitch, chosen)
		recorded_pairs.append(pair)
		prev_pair = pair
		last_bass = chosen
		p.note(chosen, beat=step * STEP_BEATS, velocity=78, duration=0.88)

	if prev_pair is not None:
		p.memory["last_pair"] = prev_pair


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)

	assert recorded_pairs, "Expected at least one sounding pair."
	# Zero voice crossings.
	for upper_pitch, lower_pitch in recorded_pairs:
		assert lower_pitch < upper_pitch, f"Voice crossing: {lower_pitch} >= {upper_pitch}"
	# Zero consecutive parallel perfect fifths or octaves.
	for idx in range(1, len(recorded_pairs)):
		assert not _is_direct_perfect(recorded_pairs[idx - 1], recorded_pairs[idx]), (
			f"Direct perfect interval: {recorded_pairs[idx - 1]} -> {recorded_pairs[idx]}"
		)
