"""Didactic example 04 - Explicit mode progressions, custom scales and bindings.

Demonstrates cross-mode interchange using ``register_scale()``,
``Section(..., key=..., scale=...)``, and ``comp.section_chords()`` across
five modes sharing a D tonal centre: ``dorian``, ``phrygian``,
``harmonic_minor``, ``melodic_minor``, and a custom ``hijaz_custom`` scale.

Renders 16 bars to ``04_section_bindings.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
MELODY_CHANNEL = 2
DRONE_CHANNEL = 3

HIJAZ_NAME = "hijaz_custom"
subsequence.register_scale(
	HIJAZ_NAME,
	[0, 1, 4, 5, 7, 8, 10],
	qualities=["major", "major", "diminished", "minor", "diminished", "augmented", "minor"],
)

MELODY_MOTIF = subsequence.Motif(
	events=[
		subsequence.MotifEvent(beat=b, pitch=subsequence.Degree(d), duration=dur, velocity=vel)
		for b, d, dur, vel in zip(
			[0.0, 0.5, 1.0, 2.0, 2.5, 3.0],
			[1, 2, 3, 5, 6, 7],
			[0.4, 0.4, 0.75, 0.4, 0.4, 0.75],
			[90, 76, 84, 92, 78, 82],
		)
	],
	length=4.0,
)

composition = subsequence.Composition(bpm=110, key="D", scale="dorian", seed=19)
composition.form([
	subsequence.Section("dorian", bars=3, energy=0.45, key="D", scale="dorian"),
	subsequence.Section("phrygian", bars=3, energy=0.5, key="D", scale="phrygian"),
	subsequence.Section("harmonic_minor", bars=3, energy=0.6, key="D", scale="harmonic_minor"),
	subsequence.Section("melodic_minor", bars=3, energy=0.65, key="D", scale="melodic_minor"),
	subsequence.Section("hijaz_custom", bars=4, energy=0.7, key="D", scale=HIJAZ_NAME),
], loop=True)
composition.harmony(cycle_beats=4)
composition.section_chords("dorian", subsequence.progression(["Dm7", "G7", "Dm7"], beats=4))
composition.section_chords("phrygian", subsequence.progression(["Dm", "Eb", "Dm"], beats=4))
composition.section_chords("harmonic_minor", subsequence.progression(["Dm", "Gm", "A7"], beats=4))
composition.section_chords("melodic_minor", subsequence.progression(["Dm", "G7", "Bm7b5"], beats=4))
composition.section_chords("hijaz_custom", subsequence.progression(["D", "Eb", "Cm", "D"], beats=4))


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def chords (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain each section's modal chord progression smoothly."""

	p.strum(chord, root=60, count=4, spacing=0.04, direction="low_to_high", velocity=(62, 78), legato=0.9)


@composition.pattern(channel=MELODY_CHANNEL, beats=4)
def mode_melody (p: subsequence.PatternBuilder) -> None:

	"""Resolve the identical degree motif inside each active mode."""

	p.motif(MELODY_MOTIF, root=62, fit=0.0)


@composition.pattern(channel=DRONE_CHANNEL, beats=4)
def drone (p: subsequence.PatternBuilder) -> None:

	"""Anchor all five modal colours over a gentle low D drone."""

	p.note(50, beat=0.0, duration=3.8, velocity=(58, 68))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
