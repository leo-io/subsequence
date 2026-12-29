"""Didactic example 04 - constrained four-voice chorale progression.

Demonstrates voice-leading constraints on a four-part ``C - F - G7 - C``
chorale using ``subsequence.Chord`` tone extraction and a compact transition
filter that avoids voice crossings, parallel fifths/octaves, and unresolved
leading-tone / seventh motion on ``G7 -> C``, while minimising total semitone
travel.

Paired with subtle dynamic phrasing so each voice breathes across the 16 bars.

Renders 16 bars to ``04_voice_constraints.mid``.
"""

import itertools
import pathlib
import typing

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

PROGRESSION = subsequence.progression(["C", "F", "G7", "C"], beats=4)
VOICE_RANGES: typing.List[typing.Tuple[int, int]] = [(43, 55), (52, 64), (60, 72), (67, 79)]

composition = subsequence.Composition(bpm=84, key="C", scale="major", seed=31)
composition.harmony(progression=PROGRESSION, cycle_beats=4)


def _has_parallel_perfect (prev: typing.Tuple[int, ...], curr: typing.Tuple[int, ...]) -> bool:

	"""Return True if any voice pair moves in parallel P5 or P8."""

	for i, j in itertools.combinations(range(len(prev)), 2):
		interval = (prev[j] - prev[i]) % 12
		if interval in (0, 7) and (curr[j] - curr[i]) % 12 == interval:
			if (curr[i] - prev[i]) * (curr[j] - prev[j]) > 0:
				return True
	return False


def _tendency_ok (prev_chord: subsequence.Chord, curr_chord: subsequence.Chord, prev: typing.Tuple[int, ...], curr: typing.Tuple[int, ...]) -> bool:

	"""Resolve leading tone up by semitone and chordal seventh down on G7 -> C."""

	if prev_chord.name() == "G7" and curr_chord.name() == "C":
		for a, b in zip(prev, curr):
			if (a % 12) == 11 and b != a + 1:
				return False
			if (a % 12) == 5 and b not in (a - 1, a - 2):
				return False
	return True


def _next_voicing (
	prev_chord: subsequence.Chord,
	curr_chord: subsequence.Chord,
	prev: typing.Tuple[int, ...],
) -> typing.Tuple[int, ...]:

	"""Pick the minimum-travel four-voice realisation satisfying all rules."""

	req_pcs = {pitch % 12 for pitch in curr_chord.tones(root=60)}
	per_voice = [[p for p in range(lo, hi + 1) if (p % 12) in req_pcs] for lo, hi in VOICE_RANGES]
	best: typing.Optional[typing.Tuple[int, typing.Tuple[int, ...]]] = None

	for cand in itertools.product(*per_voice):
		if not all(cand[i] < cand[i + 1] for i in range(3)):
			continue
		if not req_pcs.issubset({p % 12 for p in cand}):
			continue
		if _has_parallel_perfect(prev, cand):
			continue
		if not _tendency_ok(prev_chord, curr_chord, prev, cand):
			continue
		key = (sum(abs(b - a) for a, b in zip(prev, cand)), cand)
		if best is None or key < best:
			best = key

	if best is None:
		raise ValueError(f"No legal voicing for {curr_chord.name()} after {prev}")
	return best[1]


@composition.pattern(channel=1, beats=4)
def constrained_chorale (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Render the constrained four-voice chorale with gentle breath."""

	prev_chord, prev_voicing = p.memory.get("last", (None, (48, 55, 64, 72)))
	voicing = prev_voicing if prev_chord is None else _next_voicing(prev_chord, chord, prev_voicing)
	p.memory["last"] = (chord, voicing)

	for voice_idx, pitch in enumerate(voicing):
		base_vel = 80 if voice_idx in (0, 3) else 66
		p.note(pitch, beat=0.0 if voice_idx < 3 else 0.04, duration=3.55, velocity=(base_vel - 6, base_vel + 6))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
