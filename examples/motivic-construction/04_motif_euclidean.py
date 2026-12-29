"""Didactic example 04 - Motif.euclidean maximally even rhythms.

Demonstrates ``Motif.euclidean(pulses, steps, pitch, length)``, stacking
immutable Euclidean motifs with ``&``, scaling onset spacing with ``length``,
and feeding ``.onsets()`` into ``Motif.generate(rhythm=...)``.

Renders 16 bars to ``04_motif_euclidean.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

EUCLID_CHANNEL = 1
GEN_CHANNEL = 2
BASS_CHANNEL = 3

composition = subsequence.Composition(bpm=120, key="D", scale="dorian", seed=42)
composition.harmony(style="dorian_minor", cycle_beats=4, key_pull=0.35)

E38 = subsequence.Motif.euclidean(pulses=3, steps=8, pitch=62, length=4.0, durations=0.25, velocities=(74, 92))
E516 = subsequence.Motif.euclidean(pulses=5, steps=16, pitch=69, length=4.0, durations=0.2, velocities=(68, 86))
E38_WIDE = subsequence.Motif.euclidean(pulses=3, steps=8, pitch=62, length=8.0, durations=0.4, velocities=(72, 88))
STACKED = E38 & E516
GENERATED = subsequence.Motif.generate(
	rhythm=E516.onsets(),
	length=4.0,
	scale="dorian",
	velocities=(74, 94),
	durations=0.35,
	seed=11,
)


@composition.pattern(channel=EUCLID_CHANNEL, beats=4)
def euclid_part (p: subsequence.PatternBuilder) -> None:

	"""Cycle E(3,8), E(5,16), stacked (&), and doubled-length E(3,8)."""

	choices = (E38, E516, STACKED, E38_WIDE.slice(0.0, 4.0))
	p.motif(choices[p.cycle % len(choices)])


@composition.pattern(channel=GEN_CHANNEL, beats=4)
def generated_part (p: subsequence.PatternBuilder) -> None:

	"""Play the Dorian melody built from E(5,16).onsets()."""

	p.motif(GENERATED, root=62)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each Euclidean cycle with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
