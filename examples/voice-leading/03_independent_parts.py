"""Didactic example 03 - independent parts with ChordTone, Degree, and PitchSet.

Demonstrates Subsequence's Partial support for independent voice leading:
three separate SAT/bass-tenor-soprano lines using ``ChordTone``, ``Degree``,
and ``PitchSet``, with authored logic enforcing strict vertical ordering
(``low < mid < high``) and a per-voice maximum leap cap between changes.

Parameters and primitives demonstrated:
- Low voice: ``subsequence.ChordTone("root", octave=-1)`` and
  ``subsequence.ChordTone("fifth", octave=-1)`` resolved against the active chord.
- Middle voice: ``subsequence.Degree`` steps resolved against key + scale,
  choosing the nearest step to the previous middle-voice pitch.
- High voice: bounded ``subsequence.PitchSet`` upper chord/scale tones,
  selected for minimal leap within register bounds and strictly above ``mid``.
- Max-step cap: limits per-voice leap size between consecutive chord changes.

Renders 16 bars to ``03_independent_parts.mid``.
"""

import pathlib
import typing

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

PROGRESSION = ["C", "Am", "Dm", "G7"]
SCALE_PCS = [0, 2, 4, 5, 7, 9, 11]  # C major

LOW_BOUNDS = (36, 52)
MID_BOUNDS = (53, 67)
HIGH_BOUNDS = (68, 84)
MAX_STEP_MID = 5
MAX_STEP_HIGH = 5

UPPER_SET = subsequence.PitchSet([69, 71, 72, 74, 76, 77, 79, 81, 83])

composition = subsequence.Composition(bpm=90, key="C", scale="major", seed=19)
composition.harmony(progression=PROGRESSION, cycle_beats=4)

voice_history: typing.List[typing.Tuple[int, int, int]] = []


def _resolve_chord_tone (chord: subsequence.Chord, spec: subsequence.ChordTone, base_root: int = 48) -> int:

	"""Resolve a ChordTone specification into an absolute MIDI pitch."""

	tones = chord.tones(root=base_root, count=4)
	index = (spec.index - 1) % len(tones)
	return tones[index] + 12 * spec.octave


def _resolve_degree (spec: subsequence.Degree, base_root: int = 60) -> int:

	"""Resolve a 1-based Degree specification against C major."""

	zero_based = spec.step - 1
	octave_shift, scale_index = divmod(zero_based, len(SCALE_PCS))
	return base_root + 12 * (octave_shift + spec.octave) + SCALE_PCS[scale_index] + spec.chroma


def _choose_bounded_pitch (
	candidates: typing.Sequence[int],
	previous: typing.Optional[int],
	low_bound: int,
	high_bound: int,
	strictly_above: typing.Optional[int],
	max_step: int,
) -> int:

	"""Choose the candidate pitch closest to previous within bounds and ordering."""

	filtered = [
		p for p in candidates
		if low_bound <= p <= high_bound and (strictly_above is None or p > strictly_above)
	]
	if not filtered:
		raise ValueError(f"No feasible candidate in [{low_bound}, {high_bound}] above {strictly_above}")

	if previous is None:
		return filtered[0]

	within_step = [p for p in filtered if abs(p - previous) <= max_step]
	pool = within_step if within_step else filtered
	return min(pool, key=lambda p: (abs(p - previous), p))


def _compute_triad_voices (chord: subsequence.Chord, bar_index: int) -> typing.Tuple[int, int, int]:

	"""Compute (low, mid, high) MIDI pitches using ChordTone, Degree, and PitchSet."""

	prev = voice_history[-1] if voice_history else None

	# Low voice: alternate ChordTone("root", -1) and ChordTone("fifth", -1).
	low_spec = subsequence.ChordTone("root" if bar_index % 2 == 0 else "fifth", octave=-1)
	low_pitch = _resolve_chord_tone(chord, low_spec, base_root=60)
	while low_pitch < LOW_BOUNDS[0]:
		low_pitch += 12
	while low_pitch > LOW_BOUNDS[1]:
		low_pitch -= 12

	# Middle voice: candidate Degree steps in C major.
	mid_candidates = [_resolve_degree(subsequence.Degree(step), base_root=48) for step in range(4, 15)]
	mid_pitch = _choose_bounded_pitch(
		candidates=mid_candidates,
		previous=prev[1] if prev else None,
		low_bound=MID_BOUNDS[0],
		high_bound=MID_BOUNDS[1],
		strictly_above=low_pitch,
		max_step=MAX_STEP_MID,
	)

	# High voice: bounded PitchSet tones.
	high_candidates = UPPER_SET.tones()
	high_pitch = _choose_bounded_pitch(
		candidates=high_candidates,
		previous=prev[2] if prev else None,
		low_bound=HIGH_BOUNDS[0],
		high_bound=HIGH_BOUNDS[1],
		strictly_above=mid_pitch,
		max_step=MAX_STEP_HIGH,
	)

	return (low_pitch, mid_pitch, high_pitch)


@composition.pattern(channel=1, beats=4)
def independent_trio (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Place three independent parts with strict vertical ordering."""

	low_pitch, mid_pitch, high_pitch = _compute_triad_voices(chord, p.cycle)
	voice_history.append((low_pitch, mid_pitch, high_pitch))

	p.note(low_pitch, beat=0, duration=3.5, velocity=78)
	p.note(mid_pitch, beat=0, duration=3.5, velocity=72)
	p.note(high_pitch, beat=0, duration=3.5, velocity=82)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)

	assert len(voice_history) >= 16, f"Expected at least 16 chord events, got {len(voice_history)}"
	for i, (low_p, mid_p, high_p) in enumerate(voice_history):
		assert low_p < mid_p < high_p, f"Bar {i + 1}: crossing detected in {(low_p, mid_p, high_p)}"
		if i > 0:
			prev_low, prev_mid, prev_high = voice_history[i - 1]
			assert abs(mid_p - prev_mid) <= MAX_STEP_MID, f"Bar {i + 1}: mid leap exceeded cap"
			assert abs(high_p - prev_high) <= MAX_STEP_HIGH, f"Bar {i + 1}: high leap exceeded cap"
			del prev_low

	print(f"Verified {len(voice_history)} bars with zero crossings and bounded leaps.")
	for i, voicing in enumerate(voice_history[:4]):
		print(f"  Bar {i + 1} ({PROGRESSION[i]}): low={voicing[0]}, mid={voicing[1]}, high={voicing[2]}")
	print("All assertions passed.")
