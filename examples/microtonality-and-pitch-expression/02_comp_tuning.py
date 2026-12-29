"""Didactic example 02 - Global comp.tuning and pattern-local p.apply_tuning.

Demonstrates global 19-TET ``comp.tuning(equal=19, exclude_drums=True)``
paired with a pattern-local 5-limit Just Intonation override rotating
polyphonic chord voices across MIDI channels ``[1, 2, 3]``.

Renders 16 bars to ``02_comp_tuning.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 4
DRUM_CHANNEL = 10
DRUM_MAP = {"kick": 36, "snare": 38, "hat": 42}

JI_TUNING = subsequence.Tuning.from_ratios(
	[9 / 8, 5 / 4, 4 / 3, 3 / 2, 5 / 3, 15 / 8, 2 / 1],
	description="5-limit JI major",
)

composition = subsequence.Composition(bpm=104, key="D", scale="major", seed=17)
composition.tuning(equal=19, bend_range=2.0, reference_note=60, exclude_drums=True)


@composition.pattern(channel=DRUM_CHANNEL, beats=4, drum_note_map=DRUM_MAP)
def drums (p: subsequence.PatternBuilder) -> None:

	"""Standard GM drum groove kept untuned by exclude_drums=True."""

	p.sequence(steps=[0, 8], pitches=36, velocity=(92, 104), durations=0.25)
	p.sequence(steps=[4, 12], pitches=38, velocity=(82, 94), durations=0.25)
	p.sequence(steps=[0, 2, 4, 6, 8, 10, 12, 14], pitches=42, velocity=(58, 76), durations=0.125)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def global_19tet_lead (p: subsequence.PatternBuilder) -> None:

	"""Monophonic lead retuned automatically by global 19-TET."""

	p.sequence(steps=[0, 4, 8, 12], pitches=[60, 63, 66, 70], velocity=(74, 92), durations=0.82)


@composition.pattern(channel=1, beats=4)
def local_ji_poly_chords (p: subsequence.PatternBuilder) -> None:

	"""Polyphonic JI chord override rotating voices across channels [1, 2, 3]."""

	chords = [[62, 64, 66], [63, 65, 67], [65, 67, 69], [62, 64, 68]]
	for pitch in chords[p.cycle % len(chords)]:
		p.note(pitch=pitch, beat=0.0, duration=3.5, velocity=(64, 78))

	p.apply_tuning(JI_TUNING, bend_range=12.0, channels=[1, 2, 3], reference_note=62)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
