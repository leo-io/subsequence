"""Didactic example 09 - Approach half-step leading-tone targets.

Focuses exclusively on ``Approach(target)``:

- ``target``: An absolute MIDI int, a ``Degree``, or a ``ChordTone``.

Places ``Approach`` half a beat before each of three targets:
1. Absolute MIDI: ``Approach(64)`` -> resolves to ``63`` (one semitone below).
2. Scale degree: ``Approach(Degree(5))`` -> one semitone below the 5th degree.
3. Upcoming chord tone: ``Approach(ChordTone("root"))`` placed before a chord
   boundary so it reads the upcoming chord's root.

Renders 16 bars to ``09_approach.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
CHORD_CHANNEL = 2

composition = subsequence.Composition(bpm=108, key="C", scale="major", seed=42)
composition.harmony(style="pop_major", cycle_beats=4, key_pull=0.35)

approach_motif = subsequence.Motif.from_events(
	events=[
		# 1. Absolute MIDI target 64 (E4) approached from 63 (D#4).
		subsequence.MotifEvent(beat=0.0, pitch=subsequence.Approach(64), velocity=78, duration=0.4),
		subsequence.MotifEvent(beat=0.5, pitch=64, velocity=98, duration=0.8),
		# 2. Scale-degree target Degree(5) approached from a semitone below.
		subsequence.MotifEvent(beat=1.5, pitch=subsequence.Approach(subsequence.Degree(5)), velocity=80, duration=0.4),
		subsequence.MotifEvent(beat=2.0, pitch=subsequence.Degree(5), velocity=98, duration=0.8),
		# 3. Upcoming chord-tone target ChordTone("root") across the bar boundary.
		subsequence.MotifEvent(beat=3.5, pitch=subsequence.Approach(subsequence.ChordTone("root")), velocity=84, duration=0.4),
	],
	length=4.0,
)

# Verify Approach dataclass structure.
assert isinstance(approach_motif.events[0].pitch, subsequence.Approach)
assert approach_motif.events[0].pitch.target == 64
assert approach_motif.events[2].pitch.target == subsequence.Degree(5)
assert approach_motif.events[4].pitch.target == subsequence.ChordTone("root")


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def approach_lead (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Place the three Approach targets every bar."""

	_ = chord
	p.motif(approach_motif, root=60)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
