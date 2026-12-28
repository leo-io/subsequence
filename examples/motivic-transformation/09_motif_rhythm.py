"""Didactic example 09 - Motif.rhythm and Motif.onsets skeleton extraction.

Focuses on extracting reusable rhythmic structure independently of melody:

- ``rhythm() -> Motif``: Strips **both pitches and control gestures** while
  preserving onset beats, velocities, durations, and probabilities. Placing an
  un-repitched skeleton raises loudly.
- ``onsets() -> List[float]``: Returns the ordered list of note onset beats.

Renders 16 bars to ``09_motif_rhythm.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

MELODY_CHANNEL = 1
SKELETON_CHANNEL = 2

composition = subsequence.Composition(bpm=116, key="D", scale="minor", seed=42)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.25)

melody = subsequence.Motif.degrees(
	[1, 3, 5, 4, 2, 6, 5],
	beats=[0.0, 0.5, 1.25, 1.75, 2.5, 3.0, 3.5],
	velocities=[98, 76, 88, 82, 74, 92, 84],
	durations=[0.4, 0.5, 0.35, 0.5, 0.4, 0.35, 0.4],
	probabilities=[1.0, 0.95, 1.0, 0.9, 1.0, 0.95, 1.0],
	length=4.0,
)
ramp = subsequence.Motif.cc_ramp(74, 20, 118, beat_start=0.0, beat_end=4.0, length=4.0)
source = melody & ramp
original_events = source.events

skel = source.rhythm()
beats = source.onsets()
repitched = skel.pitched(subsequence.Degree(1))

assert source.events == original_events
assert skel.controls == ()
assert all(e.pitch is None for e in skel.events)
assert repitched.onsets() == beats
for src, dst in zip(source.events, skel.events):
	assert (src.beat, src.velocity, src.duration, src.probability) == (
		dst.beat,
		dst.velocity,
		dst.duration,
		dst.probability,
	)

# Placing an un-repitched skeleton raises ValueError.
raised = False
temp = subsequence.Composition(bpm=120, key="C", scale="major", seed=1)


@temp.pattern(channel=1, beats=4)
def bad_part (p: subsequence.PatternBuilder) -> None:

	"""Attempt to place a pitchless skeleton."""

	global raised
	try:
		p.motif(skel)
	except ValueError:
		raised = True


temp.render(bars=1, filename=OUTPUT_MIDI, split_channels=False)
assert raised, "Expected placing an un-repitched skeleton to raise ValueError"


@composition.pattern(channel=MELODY_CHANNEL, beats=4)
def melodic_part (p: subsequence.PatternBuilder) -> None:

	"""Play the original melody with its control ramp."""

	p.motif(source, root=62, fit=0.0)


@composition.pattern(channel=SKELETON_CHANNEL, beats=4)
def skeleton_part (p: subsequence.PatternBuilder) -> None:

	"""Play the extracted rhythmic skeleton repitched onto Degree(1)."""

	p.motif(repitched, root=50, fit=0.0)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
