"""Didactic example 02 - Section key and scale overrides with absolute pedal.

Demonstrates ``Section(name, bars, energy=0.5, key=..., scale=...)`` resolving
a single degree-based motif across four tonal centres while an absolute C3
pedal stays fixed underneath:

1. ``C ionian``
2. ``C dorian``
3. ``C phrygian``
4. ``F ionian``

Renders 16 bars to ``02_section.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

MOTIF_CHANNEL = 1
PEDAL_CHANNEL = 2
HARMONY_CHANNEL = 3

SHARED_MOTIF = subsequence.Motif(
	events=[
		subsequence.MotifEvent(beat=b, pitch=subsequence.Degree(d), duration=dur, velocity=vel)
		for b, d, dur, vel in zip(
			[0.0, 0.75, 1.5, 2.25, 3.0],
			[1, 2, 3, 6, 7],
			[0.6, 0.6, 0.6, 0.6, 0.75],
			[94, 80, 86, 88, 82],
		)
	],
	length=4.0,
)

composition = subsequence.Composition(bpm=114, key="C", scale="ionian", seed=7)
composition.form([
	subsequence.Section("c_ionian", bars=4, energy=0.5, key="C", scale="ionian"),
	subsequence.Section("c_dorian", bars=4, energy=0.5, key="C", scale="dorian"),
	subsequence.Section("c_phrygian", bars=4, energy=0.5, key="C", scale="phrygian"),
	subsequence.Section("f_ionian", bars=4, energy=0.5, key="F", scale="ionian"),
], loop=True)
composition.harmony(cycle_beats=4)


@composition.pattern(channel=MOTIF_CHANNEL, beats=4)
def modal_motif (p: subsequence.PatternBuilder) -> None:

	"""Place the identical degree motif with fit=0.0 so section modes rule."""

	octave = 72 if p.cycle % 2 == 1 else 60
	p.motif(SHARED_MOTIF, root=octave, fit=0.0).scale_velocities([1.0, 0.88, 0.96, 0.9, 0.94])


@composition.pattern(channel=PEDAL_CHANNEL, beats=4)
def fixed_pedal (p: subsequence.PatternBuilder) -> None:

	"""Hold a fixed absolute C3 pedal across every modal shift."""

	p.note(48, beat=0.0, duration=3.75, velocity=(64, 76))


@composition.pattern(channel=HARMONY_CHANNEL, beats=4, voice_leading=True)
def modal_halo (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Support each section with quiet voice-led chords."""

	p.chord(chord, root=60, count=3, velocity=(48, 60), legato=0.9)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
