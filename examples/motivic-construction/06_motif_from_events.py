"""Didactic example 06 - Motif.from_events, Motif.empty, and MotifEvent.

Demonstrates constructing immutable motifs from explicit ``MotifEvent``
objects (including simultaneous dyads and per-event ``fit`` metadata) and an
embedded ``ControlEvent`` CC74 sweep, paired with ``Motif.empty()`` identity
composition.

Renders 16 bars to ``06_motif_from_events.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
BASS_CHANNEL = 2

composition = subsequence.Composition(bpm=112, key="C", scale="major", seed=42)
composition.harmony(style="functional_major", cycle_beats=4, key_pull=0.35)

EVENTS = [
	subsequence.MotifEvent(beat=0.0, pitch=60, velocity=94, duration=1.0, fit=0.0),
	subsequence.MotifEvent(beat=0.0, pitch=64, velocity=88, duration=1.0, fit=0.0),
	subsequence.MotifEvent(beat=1.5, pitch=67, velocity=84, duration=0.75, probability=1.0),
	subsequence.MotifEvent(beat=2.5, pitch=72, velocity=98, duration=0.8, fit=1.0),
]
CC_SWEEP = subsequence.ControlEvent(
	beat=0.0,
	signal=subsequence.motifs.CC(74),
	start=24,
	end=110,
	span=4.0,
	shape="linear",
)
M_INFERRED = subsequence.Motif.from_events(events=EVENTS, length=None, controls=(CC_SWEEP,))
M_EXPLICIT = subsequence.Motif.from_events(events=EVENTS, length=6.0, controls=(CC_SWEEP,))


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def explicit_part (p: subsequence.PatternBuilder) -> None:

	"""Alternate inferred-length and explicit-length motifs with CC74 sweep."""

	target = M_INFERRED if p.cycle % 2 == 0 else M_EXPLICIT.slice(0.0, 4.0)
	p.motif(subsequence.Motif.empty().then(target))


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
