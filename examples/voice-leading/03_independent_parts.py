"""Didactic example 03 - independent voices over a common progression.

A chord-relative bass alternates roots and fifths. Two MelodicState
instances retain separate histories while drawing on the same harmony.
Their disjoint registers prevent crossing. The soprano uses a PitchSet
to restrict its choices to an open pentatonic colour.

Renders 16 bars to 03_independent_parts.mid.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

composition = subsequence.Composition(bpm=90, key="C", scale="major", seed=19)
composition.harmony(progression=["C", "Am", "Dm", "G7"], cycle_beats=4)

BASS = subsequence.Motif.from_events([
	subsequence.MotifEvent(beat=0, pitch=subsequence.ChordTone("root"), duration=3.1, velocity=90),
	subsequence.MotifEvent(beat=4, pitch=subsequence.ChordTone("fifth"), duration=3.1, velocity=84),
], length=8)
TENOR = subsequence.MelodicState(low=53, high=65, nir_strength=0.8, chord_weight=0.7)
SOPRANO = subsequence.MelodicState(key="C", mode="major", low=67, high=81)
SOPRANO.set_pool(subsequence.PitchSet([67, 69, 72, 74, 76, 79, 81]).tones())


@composition.pattern(channel=1, beats=4)
def bass_voice (p: subsequence.PatternBuilder) -> None:

	"""Resolve each bar of the two-bar figure against its own chord."""

	p.phrase(BASS, root=36, velocity=(82, 94))


@composition.pattern(channel=2, beats=4)
def inner_voice (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Move twice per bar, favouring the current chord."""

	p.melody(TENOR, spacing=2, duration=1.8, velocity=(64, 78), chord_tones=chord.tones(60))


@composition.pattern(channel=3, beats=4)
def upper_voice (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Hold a single upper colour across both tenor notes."""

	p.melody(SOPRANO, spacing=4, duration=3.5, velocity=(70, 86), chord_tones=chord.tones(72))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
