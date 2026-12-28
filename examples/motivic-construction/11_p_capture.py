"""Didactic example 11 - p.capture lossy absolute-MIDI capture contract.

Focuses exclusively on ``PatternBuilder.capture(beat=0.0, span=4.0)``:

- Reads placed notes inside ``[beat, beat + span)`` back out as an immutable
  **absolute MIDI** ``Motif`` shifted so window start equals ``0.0``.
- Relative pitch intent (``Degree``, ``ChordTone``), unrolled ``probability``,
  and embedded ``ControlEvent`` gestures are intentionally lost.
- Replaying the captured motif under a different ``root`` (``48`` vs ``72``)
  produces the exact same absolute MIDI pitches.

Renders 16 bars to ``11_p_capture.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

SOURCE_CHANNEL = 1
REPLAY_CHANNEL = 2

composition = subsequence.Composition(bpm=112, key="C", scale="major", seed=42)
composition.harmony(style="pop_major", cycle_beats=4, key_pull=0.35)

# Source motif with relative Degrees, a probability=0.7 note, and a CC74 ramp.
source_motif = subsequence.Motif.from_events(
	events=[
		subsequence.MotifEvent(beat=0.0, pitch=subsequence.Degree(1), velocity=96, duration=0.5),
		subsequence.MotifEvent(beat=1.0, pitch=subsequence.Degree(3), velocity=92, duration=0.5),
		subsequence.MotifEvent(beat=2.0, pitch=subsequence.Degree(5), velocity=98, duration=0.5, probability=0.7),
		subsequence.MotifEvent(beat=3.0, pitch=subsequence.Degree(7), velocity=88, duration=0.5),
	],
	length=4.0,
	controls=(
		subsequence.ControlEvent(
			beat=0.0,
			signal=subsequence.motifs.CC(74),
			start=30,
			end=110,
			span=4.0,
			shape="linear",
		),
	),
)

captured_cache: dict = {}


@composition.pattern(channel=SOURCE_CHANNEL, beats=4)
def source_part (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Place source_motif and capture the [1.0, 3.0) window on cycle 0."""

	_ = chord
	p.motif(source_motif, root=60)

	if p.cycle == 0:
		cap = p.capture(beat=1.0, span=2.0)
		assert cap.length == 2.0
		assert len(cap.controls) == 0
		assert all(isinstance(event.pitch, int) for event in cap.events)
		assert all(event.probability == 1.0 for event in cap.events)
		assert all(0.0 <= event.beat < 2.0 for event in cap.events)
		captured_cache["cap"] = cap


@composition.pattern(channel=REPLAY_CHANNEL, beats=4)
def replay_part (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Replay the captured motif under contrasting root= arguments (48 vs 72)."""

	_ = chord
	cap = captured_cache.get("cap")

	if cap is None:
		return

	if p.cycle % 2 == 0:
		p.motif(cap, beat=0.0, root=48)
		p.motif(cap, beat=2.0, root=72)
	else:
		p.motif(cap, beat=0.0, root=72)
		p.motif(cap, beat=2.0, root=48)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
