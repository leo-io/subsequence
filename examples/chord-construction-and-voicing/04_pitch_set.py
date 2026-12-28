"""Didactic example 04 - PitchSet: fixed absolute MIDI sonorities.

Focuses exclusively on ``subsequence.PitchSet(pitches)``:

- ``pitches``: Any iterable of absolute MIDI notes. Unlike a ``Chord`` there is
  no root pitch class or quality - the sonority is exactly the notes given.

The set is built from the deliberately unsorted voicing ``[69, 60, 65, 74, 60]``
(note the repeated 60) and placed through ``p.chord()`` at two ``root`` values.
Spec deviations, following the real API:

- ``PitchSet`` stores a **sorted** tuple but does **not** deduplicate, so the
  repeated 60 survives and the set holds five pitches. ``.intervals()`` therefore
  starts ``[0, 0, 5, 9, 14]``.
- ``.tones(root=...)`` ignores ``root`` by design, but ``inversion`` and ``count``
  are honoured (inversion rotates the lowest pitch up an octave, count cycles
  the set upward), exactly as for ``Chord.tones()``.

Assertions confirm sorting, the invariance of ``.tones(root=48)`` against
``.tones(root=72)``, and that ``p.chord(pitch_set, root=...)`` places identical
pitches whichever root is passed. The render alternates the set with ``root=48``
and ``root=72`` bar by bar (they sound identical), then rotates it by
``inversion=1`` and widens it with ``count=7``.

Renders 16 bars to ``04_pitch_set.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1

SONORITY = subsequence.PitchSet([69, 60, 65, 74, 60])

assert SONORITY.pitches == (60, 60, 65, 69, 74)
assert SONORITY.intervals() == [0, 0, 5, 9, 14]
assert SONORITY.name() == "PitchSet(60, 60, 65, 69, 74)"

# Strictly absolute: the root argument never moves the pitches.
assert SONORITY.tones(root=48) == SONORITY.tones(root=72) == [60, 60, 65, 69, 74]

# Inversion and count are honoured, root still is not.
assert SONORITY.tones(root=48, inversion=1) == [60, 65, 69, 74, 72]
assert SONORITY.tones(root=72, inversion=1) == SONORITY.tones(root=48, inversion=1)
assert SONORITY.tones(root=48, count=7) == [60, 60, 65, 69, 74, 72, 72]

# Placed through p.chord() the notes are identical whatever root is passed.
import random

import subsequence.pattern
import subsequence.pattern_builder


def placed_pitches (root: int) -> list:

	"""Build one bar and return the sorted pitches p.chord() placed."""

	pattern = subsequence.pattern.Pattern(channel=0, length=4.0)
	builder = subsequence.pattern_builder.PatternBuilder(pattern, cycle=0, rng=random.Random(4))
	builder.chord(SONORITY, root=root)

	return sorted(note.pitch for step in pattern.steps.values() for note in step.notes)


assert placed_pitches(48) == placed_pitches(72) == [60, 60, 65, 69, 74]

composition = subsequence.Composition(bpm=84, key="C", scale="ionian", seed=4)


@composition.pattern(channel=CHORD_CHANNEL, bars=4)
def sonority (p: subsequence.PatternBuilder) -> None:

	"""One 4-bar pass per comparison: low root, high root, inversion, count."""

	phase = p.cycle % 4

	for bar in range(4):

		if phase == 0:
			p.chord(SONORITY, root=48, velocity=80, duration=3.5, beat=bar * 4.0)
		elif phase == 1:
			p.chord(SONORITY, root=72, velocity=80, duration=3.5, beat=bar * 4.0)
		elif phase == 2:
			p.chord(SONORITY, root=60, inversion=1, velocity=80, duration=3.5, beat=bar * 4.0)
		else:
			p.chord(SONORITY, root=60, count=7, velocity=80, duration=3.5, beat=bar * 4.0)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
