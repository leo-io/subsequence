"""Didactic example 11 - p.capture lossy absolute-MIDI capture contract.

Demonstrates ``PatternBuilder.capture(beat=1.0, span=2.0)`` capturing placed
notes into an immutable absolute-MIDI ``Motif`` (dropping relative pitch
intent, probability, and control ramps) and replaying it regardless of
``root``.

Renders 16 bars to ``11_p_capture.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

SOURCE_CHANNEL = 1
REPLAY_CHANNEL = 2
BASS_CHANNEL = 3

composition = subsequence.Composition(bpm=112, key="C", scale="major", seed=42)
composition.harmony(style="functional_major", cycle_beats=4, key_pull=0.35)

SOURCE_MOTIF = subsequence.Motif.from_events(
	events=[
		subsequence.MotifEvent(beat=0.0, pitch=subsequence.Degree(1), velocity=94, duration=0.5),
		subsequence.MotifEvent(beat=1.0, pitch=subsequence.Degree(3), velocity=88, duration=0.5),
		subsequence.MotifEvent(beat=2.0, pitch=subsequence.Degree(5), velocity=96, duration=0.5, probability=0.8),
		subsequence.MotifEvent(beat=3.0, pitch=subsequence.Degree(7), velocity=84, duration=0.5),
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


@composition.pattern(channel=SOURCE_CHANNEL, beats=4)
def source_part (p: subsequence.PatternBuilder) -> None:

	"""Place SOURCE_MOTIF and capture the [1.0, 3.0) window on cycle 0."""

	p.motif(SOURCE_MOTIF, root=60)
	if p.cycle == 0:
		p.data["cap"] = p.capture(beat=1.0, span=2.0)


@composition.pattern(channel=REPLAY_CHANNEL, beats=4)
def replay_part (p: subsequence.PatternBuilder) -> None:

	"""Replay the captured absolute-MIDI motif under contrasting roots."""

	cap = p.data.get("cap")
	if cap is None:
		return

	p.motif(cap, beat=0.0, root=48 if p.cycle % 2 == 0 else 72)
	p.motif(cap, beat=2.0, root=72 if p.cycle % 2 == 0 else 48)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Ground the source and captured replay with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(78, 90))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
