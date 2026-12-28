"""Didactic example 08 - Phrase.pitched, rhythm, and with_velocity.

Focuses on segment-preserving pitch, rhythmic abstraction, and dynamic
transformations:

- ``rhythm()``: Strips pitches segment-wise to produce a phrase-shaped
  rhythmic skeleton.
- ``pitched(spec)``: Replaces every pitch segment-wise (here ``Degree(5)``).
- ``with_velocity(velocity)``: Replaces every note's velocity segment-wise
  (here ``88``).

Chains ``skel = ph.rhythm()``, ``repitched = skel.pitched(Degree(5))``, and
``level = repitched.with_velocity(88)``, asserting segment count, segment
lengths, and onset lists are preserved identically after every operation.

Renders 16 bars to ``08_phrase_pitched.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

ORIGINAL_CHANNEL = 1
REPITCHED_CHANNEL = 2

seg_1 = subsequence.motif(
	[1, 3, 5, 3],
	beats=[0.0, 0.5, 1.5, 3.0],
	velocities=[96, 70, 84, 62],
	length=4.0,
)
seg_2 = subsequence.motif(
	[4, 2, 1, None],
	beats=[0.0, 1.0, 2.0, 3.0],
	velocities=[100, 74, 80, 0],
	length=4.0,
)
ph = subsequence.Phrase([seg_1, seg_2])

skel = ph.rhythm()
repitched = skel.pitched(subsequence.Degree(5))
level = repitched.with_velocity(88)

expected_lengths = [s.length for s in ph.segments]
expected_onsets = [[e.beat for e in s.events] for s in ph.segments]

for stage in (skel, repitched, level):
	assert len(stage.segments) == len(ph.segments)
	assert [s.length for s in stage.segments] == expected_lengths
	assert [[e.beat for e in s.events] for s in stage.segments] == expected_onsets

assert all(e.velocity == 88 for s in level.segments for e in s.events if e.pitch is not None)

composition = subsequence.Composition(bpm=116, key="C", scale="major", seed=42)
composition.harmony(style="functional_major", cycle_beats=4, key_pull=0.25)


@composition.pattern(channel=ORIGINAL_CHANNEL, beats=4)
def original_part (p: subsequence.PatternBuilder) -> None:

	"""Play the original multi-segment phrase."""

	p.phrase(ph, root=60, fit=0.0)


@composition.pattern(channel=REPITCHED_CHANNEL, beats=4)
def level_part (p: subsequence.PatternBuilder) -> None:

	"""Play the repitched, level-velocity phrase."""

	p.phrase(level, root=72, fit=0.0)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
