"""Didactic example 04 - polyphonic voice-leading constraint solver (Custom).

Because Subsequence has no built-in general-purpose polyphonic CSP voice-leading
solver, this example implements an explicit bounded search over candidate MIDI
voicings for a 4-voice progression ``C -> F -> G7 -> C``.

Constraints enforced on every transition:
1. Voice ranges: fixed per-voice ``(low, high)`` MIDI bounds.
2. No voice crossings: ``v_i < v_{i+1}`` for all adjacent voices.
3. No parallel perfect fifths or octaves between consecutive sonorities.
4. Tendency-tone resolution on ``G7 -> C``:
   - Leading tone (B, pc 11) resolves up by semitone to C (pc 0).
   - Chordal seventh (F, pc 5) resolves down by step to E (pc 4).
5. Objective: minimise total semitone travel ``sum(abs(b - a))``, breaking
   ties deterministically by ascending pitch tuple.

Raises ``ValueError`` cleanly if any transition has no feasible candidate.

Renders 16 bars to ``04_voice_constraints.mid``.
"""

import itertools
import pathlib
import typing

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

PROGRESSION = ["C", "F", "G7", "C"]
VOICE_RANGES: typing.List[typing.Tuple[int, int]] = [
	(43, 55),  # Bass
	(52, 64),  # Tenor
	(60, 72),  # Alto
	(67, 79),  # Soprano
]

CHORD_PCS: typing.Dict[str, typing.Tuple[int, ...]] = {
	"C": (0, 4, 7),
	"F": (5, 9, 0),
	"G7": (7, 11, 2, 5),
}

composition = subsequence.Composition(bpm=84, key="C", scale="major", seed=31)
composition.harmony(progression=PROGRESSION, cycle_beats=4)


def _candidates_for_voice (
	pitch_classes: typing.Sequence[int],
	low: int,
	high: int,
) -> typing.List[int]:

	"""Enumerate all MIDI pitches in [low, high] matching any pitch class."""

	pc_set = set(pitch_classes)
	return [p for p in range(low, high + 1) if (p % 12) in pc_set]


def _has_parallel_perfect (
	prev: typing.Tuple[int, ...],
	curr: typing.Tuple[int, ...],
) -> bool:

	"""Return True if any voice pair moves in parallel P5 or P8."""

	n = len(prev)
	for i in range(n):
		for j in range(i + 1, n):
			if prev[i] == curr[i] and prev[j] == curr[j]:
				continue
			prev_int = abs(prev[j] - prev[i]) % 12
			curr_int = abs(curr[j] - curr[i]) % 12
			if prev_int in (0, 7) and curr_int == prev_int:
				motion_i = curr[i] - prev[i]
				motion_j = curr[j] - prev[j]
				if motion_i != 0 and motion_j != 0 and (motion_i > 0) == (motion_j > 0):
					return True
	return False


def _tendency_tones_ok (
	prev_symbol: str,
	curr_symbol: str,
	prev: typing.Tuple[int, ...],
	curr: typing.Tuple[int, ...],
) -> bool:

	"""Enforce leading-tone and chordal-seventh resolution on G7 -> C."""

	if prev_symbol == "G7" and curr_symbol == "C":
		for a, b in zip(prev, curr):
			if (a % 12) == 11 and b != a + 1:
				return False
			if (a % 12) == 5 and b not in (a - 1, a - 2):
				return False
	return True


def _is_complete_voicing (voicing: typing.Tuple[int, ...], required_pcs: typing.Tuple[int, ...]) -> bool:

	"""Ensure every pitch class of the chord is represented at least once."""

	present = {p % 12 for p in voicing}
	return all(pc in present for pc in required_pcs)


def solve_transition (
	prev_symbol: str,
	curr_symbol: str,
	prev: typing.Tuple[int, ...],
) -> typing.Tuple[int, ...]:

	"""Return the minimum-travel feasible 4-voice voicing for curr_symbol."""

	req_pcs = CHORD_PCS[curr_symbol]
	per_voice = [_candidates_for_voice(req_pcs, lo, hi) for lo, hi in VOICE_RANGES]

	best: typing.Optional[typing.Tuple[int, typing.Tuple[int, ...]]] = None

	for cand in itertools.product(*per_voice):
		# No voice crossings.
		if not all(cand[i] < cand[i + 1] for i in range(len(cand) - 1)):
			continue
		if not _is_complete_voicing(cand, req_pcs):
			continue
		if _has_parallel_perfect(prev, cand):
			continue
		if not _tendency_tones_ok(prev_symbol, curr_symbol, prev, cand):
			continue

		travel = sum(abs(b - a) for a, b in zip(prev, cand))
		key = (travel, cand)
		if best is None or key < best:
			best = key

	if best is None:
		raise ValueError(f"No feasible transition from {prev_symbol} {prev} to {curr_symbol}")

	return best[1]


def solve_progression (symbols: typing.Sequence[str]) -> typing.List[typing.Tuple[int, ...]]:

	"""Solve the entire progression starting from a clean C major voicing."""

	voicings: typing.List[typing.Tuple[int, ...]] = [(48, 55, 64, 72)]
	for i in range(1, len(symbols)):
		next_v = solve_transition(symbols[i - 1], symbols[i], voicings[-1])
		voicings.append(next_v)
	return voicings


SOLVED_VOICINGS = solve_progression(PROGRESSION * 4)


@composition.pattern(channel=1, beats=4)
def constrained_chorale (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Render the pre-solved constraint-checked 4-voice progression."""

	del chord
	voicing = SOLVED_VOICINGS[p.cycle % len(SOLVED_VOICINGS)]
	for pitch in voicing:
		p.note(pitch, beat=0, duration=3.5, velocity=76)


if __name__ == "__main__":

	symbols = PROGRESSION * 4
	for i in range(len(SOLVED_VOICINGS)):
		curr = SOLVED_VOICINGS[i]
		assert all(curr[j] < curr[j + 1] for j in range(len(curr) - 1)), f"Crossing at bar {i + 1}: {curr}"
		if i > 0:
			prev = SOLVED_VOICINGS[i - 1]
			assert not _has_parallel_perfect(prev, curr), f"Parallel P5/P8 at bar {i + 1}: {prev} -> {curr}"
			assert _tendency_tones_ok(symbols[i - 1], symbols[i], prev, curr), (
				f"Unresolved tendency tone at bar {i + 1}: {symbols[i - 1]} {prev} -> {symbols[i]} {curr}"
			)

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)

	print(f"Solved {len(SOLVED_VOICINGS)} bars with all hard constraints satisfied:")
	for i in range(4):
		print(f"  Bar {i + 1} ({symbols[i]:2s}): {SOLVED_VOICINGS[i]}")
	print("All assertions passed.")
