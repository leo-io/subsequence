"""Didactic example 06 - Progression.inversions: fixed and cycling inversions.

Focuses exclusively on ``Progression.inversions(spec)``:

- ``spec``: A single ``int`` applied to every span, or a list cycled per span
  (a list shorter than the progression wraps back to its first entry).

The progression is the four seventh chords ``Cmaj7, Am7, Fmaj7, G7`` at four
beats each, voiced at a fixed root of 60. Four 4-bar passes compare:

1. ``inversions(0)`` - root position.
2. ``inversions(1)`` - fixed first inversion (the third in the bass).
3. ``inversions([0, 1, 2])`` - cycling list shorter than the progression, so slot 4
   wraps to inversion ``0``.
4. ``inversions(2)`` - fixed second inversion (the fifth in the bass).

Assertions track the lowest pitch of each span in every variant. For an inversion
``n`` of a chord with ``k`` tones, the bass is chord tone ``n % k`` - the voices
rotate modulo the chord size - and the source progression is never mutated.

Renders 16 bars to ``06_progression_inversions.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
ROOT = 60

BASE = subsequence.progression(["Cmaj7", "Am7", "Fmaj7", "G7"], beats=4)

ROOT_POSITION = BASE.inversions(0)
FIRST = BASE.inversions(1)
CYCLING = BASE.inversions([0, 1, 2])
SECOND = BASE.inversions(2)

VARIANTS = [ROOT_POSITION, FIRST, CYCLING, SECOND]


def bass_pitches (prog: subsequence.Progression) -> list:

	"""The lowest MIDI pitch of each span - the bass voice."""

	return [min(span.tones(ROOT)) for span in prog.spans]


def expected_inversions (spec: object, slots: int) -> list:

	"""Inversion per slot: an int for all slots, or a list cycled."""

	if isinstance(spec, int):
		return [spec] * slots

	return [spec[i % len(spec)] for i in range(slots)]  # type: ignore[index]


def check (prog: subsequence.Progression, spec: object) -> None:

	"""Each span's bass is the chord tone selected by its inversion, modulo size."""

	for span, inversion, bass in zip(prog.spans, expected_inversions(spec, len(prog.spans)), bass_pitches(prog)):
		intervals = span.chord.intervals()
		expected_pc = (span.chord.root_pc + intervals[inversion % len(intervals)]) % 12
		assert span.inversion == inversion
		assert bass % 12 == expected_pc


check(ROOT_POSITION, 0)
check(FIRST, 1)
check(CYCLING, [0, 1, 2])
check(SECOND, 2)

# Slot 4 of the 3-entry cycle wraps back to root position.
assert [span.inversion for span in CYCLING.spans] == [0, 1, 2, 0]
assert bass_pitches(CYCLING)[3] == bass_pitches(ROOT_POSITION)[3]

# Root position puts the chord root in the bass; a pitch only ever moves up.
assert [pitch % 12 for pitch in bass_pitches(ROOT_POSITION)] == [0, 9, 5, 7]
assert all(upper >= lower for upper, lower in zip(bass_pitches(FIRST), bass_pitches(ROOT_POSITION)))

# The source progression is immutable.
assert all(span.inversion == 0 for span in BASE.spans)
assert FIRST is not BASE and CYCLING is not BASE

composition = subsequence.Composition(bpm=88, key="C", scale="ionian", seed=6)


@composition.pattern(channel=CHORD_CHANNEL, bars=4)
def inversions (p: subsequence.PatternBuilder) -> None:

	"""Play one inversion variant per 4-bar pass as block chords."""

	variant = VARIANTS[p.cycle % len(VARIANTS)]

	for chord, start, length in p.progression(variant, harmonic_rhythm=4):
		p.chord(chord, root=ROOT, velocity=84, duration=length - 0.25, beat=start)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
