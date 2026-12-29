"""Higher-level musical composition example 04 - independent interacting voices.

Demonstrates two species-inspired D-dorian voices using separate
``MelodicState`` instances sharing an attack grid through ``p.data["cantus"]``
to avoid voice crossings, direct motion into perfect intervals, and leaps
wider than an octave.

Renders 16 bars to ``04_independent_voices.mid``.
"""

import pathlib
import typing

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

UPPER_CHANNEL = 1
LOWER_CHANNEL = 2

composition = subsequence.Composition(bpm=98, key="D", scale="dorian", seed=4)
composition.harmony(style="dorian_minor", cycle_beats=4, key_pull=0.35)

UPPER_STATE = subsequence.MelodicState(key="D", mode="dorian", low=62, high=79, nir_strength=0.75, chord_weight=0.55)
LOWER_STATE = subsequence.MelodicState(key="D", mode="dorian", low=45, high=64, nir_strength=0.7, chord_weight=0.6)
PERFECT_MOD_12 = {0, 7}


def _is_direct_perfect (prev_pair: typing.Optional[typing.Tuple[int, int]], curr_pair: typing.Tuple[int, int]) -> bool:

	"""Return True for similar motion into a perfect interval."""

	if prev_pair is None or abs(curr_pair[0] - curr_pair[1]) % 12 not in PERFECT_MOD_12:
		return False
	return (curr_pair[0] - prev_pair[0]) * (curr_pair[1] - prev_pair[1]) > 0


@composition.pattern(channel=UPPER_CHANNEL, beats=4)
def cantus_voice (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Upper voice: publishes quarter-note pitches to p.data['cantus']."""

	tones = chord.tones(root=62, count=3)
	pitches: typing.List[int] = []
	for step in range(4):
		choice = UPPER_STATE.choose_next(chord_tones=tones, rng=p.rng, beat=step * 1.0)
		if choice is None:
			choice = tones[0]
		UPPER_STATE.record(choice)
		pitches.append(choice)
		p.note(choice, beat=step * 1.0, velocity=(74, 90), duration=0.88)
	p.data["cantus"] = pitches


@composition.pattern(channel=LOWER_CHANNEL, beats=4)
def counter_voice (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Lower voice: selects counterpoint notes avoiding crossings and parallels."""

	cantus: typing.List[int] = p.data.get("cantus", [])
	pool = subsequence.scale_notes("D", "dorian", low=45, high=64)
	prev_pair: typing.Optional[typing.Tuple[int, int]] = p.memory.get("last_pair")
	last_bass = prev_pair[1] if prev_pair is not None else None

	for step, upper_pitch in enumerate(cantus):
		candidates = [
			n for n in pool
			if n < upper_pitch
			and (last_bass is None or abs(n - last_bass) <= 12)
			and not _is_direct_perfect(prev_pair, (upper_pitch, n))
		]
		if not candidates:
			continue

		LOWER_STATE.set_pool(candidates)
		chosen = LOWER_STATE.choose_next(chord_tones=chord.tones(root=48, count=3), rng=p.rng, beat=step * 1.0)
		if chosen is None:
			chosen = candidates[0]
		LOWER_STATE.record(chosen)
		prev_pair = (upper_pitch, chosen)
		last_bass = chosen
		p.note(chosen, beat=step * 1.0, velocity=(68, 84), duration=0.88)

	if prev_pair is not None:
		p.memory["last_pair"] = prev_pair


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
