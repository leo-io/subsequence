"""Didactic example 04 - Explicit mode progressions, custom scales and section bindings.

Focuses on arbitrary cross-mode interchange beyond ``Progression.borrow()``
(Partial support) using:

- ``register_scale(name, intervals, qualities=None)``: Registers a custom
  seven-note scale (``"hijaz_custom"``) with explicit diatonic qualities.
- ``comp.section_chords(section_name, progression)``: Binds explicit
  parallel-mode progressions (``dorian``, ``phrygian``, ``harmonic_minor``,
  ``melodic_minor``, and ``hijaz_custom``) to dedicated sections.
- ``Section(name, bars, key=..., scale=...)``: Switches the active mode per
  section while a fixed absolute MIDI drone pitch (D3 = 50) anchors the
  tonality across all 16 bars.

Section layout (16 bars total):
- ``dorian`` (3 bars)
- ``phrygian`` (3 bars)
- ``harmonic_minor`` (3 bars)
- ``melodic_minor`` (3 bars)
- ``hijaz_custom`` (4 bars)

Renders 16 bars to ``04_section_bindings.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
MELODY_CHANNEL = 2
DRONE_CHANNEL = 3

DRONE_MIDI = 50  # Absolute D3 drone anchoring every section.

# Register a custom Hijaz-flavoured scale with explicit chord qualities.
HIJAZ_NAME = "hijaz_custom"
HIJAZ_INTERVALS = [0, 1, 4, 5, 7, 8, 10]
HIJAZ_QUALITIES = [
	"major",
	"major",
	"diminished",
	"minor",
	"diminished",
	"augmented",
	"minor",
]
subsequence.register_scale(HIJAZ_NAME, HIJAZ_INTERVALS, qualities = HIJAZ_QUALITIES)

# Verify the custom scale pitch classes resolve from D (pitch class 2).
assert subsequence.intervals.scale_pitch_classes(2, HIJAZ_NAME) == [2, 3, 6, 7, 9, 10, 0]

# Shared degree melody cycling over each section's active scale.
melody_motif = subsequence.Motif(
	events = [
		subsequence.MotifEvent(beat = b, pitch = subsequence.Degree(d), duration = dur, velocity = vel)
		for b, d, dur, vel in zip(
			[0.0, 0.5, 1.0, 2.0, 2.5, 3.0],
			[1, 2, 3, 5, 6, 7],
			[0.4, 0.4, 0.75, 0.4, 0.4, 0.75],
			[92, 78, 86, 94, 80, 84],
		)
	],
	length = 4.0,
)

composition = subsequence.Composition(bpm = 110, key = "D", scale = "dorian", seed = 19)

composition.form([
	subsequence.Section("dorian", bars = 3, energy = 0.45, key = "D", scale = "dorian"),
	subsequence.Section("phrygian", bars = 3, energy = 0.50, key = "D", scale = "phrygian"),
	subsequence.Section("harmonic_minor", bars = 3, energy = 0.60, key = "D", scale = "harmonic_minor"),
	subsequence.Section("melodic_minor", bars = 3, energy = 0.65, key = "D", scale = "melodic_minor"),
	subsequence.Section("hijaz_custom", bars = 4, energy = 0.70, key = "D", scale = HIJAZ_NAME),
])

# Bind explicit parallel-mode progressions to each dedicated section.
composition.section_chords("dorian", subsequence.progression(["Dm7", "G7", "Dm7"], beats = 4))
composition.section_chords("phrygian", subsequence.progression(["Dm", "Eb", "Dm"], beats = 4))
composition.section_chords("harmonic_minor", subsequence.progression(["Dm", "Gm", "A7"], beats = 4))
composition.section_chords("melodic_minor", subsequence.progression(["Dm", "G7", "Bm7b5"], beats = 4))
composition.section_chords("hijaz_custom", subsequence.progression(["D", "Eb", "Cm", "D"], beats = 4))


@composition.pattern(channel = CHORD_CHANNEL, beats = 4)
def chords (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain each section's explicitly bound chord progression."""

	p.chord(chord, root = 60, duration = 3.5, velocity = 74)


@composition.pattern(channel = MELODY_CHANNEL, beats = 4)
def mode_melody (p: subsequence.PatternBuilder) -> None:

	"""Play the identical degree motif against each section's mode (including hijaz_custom)."""

	p.motif(melody_motif, root = 62, fit = 0.0)


@composition.pattern(channel = DRONE_CHANNEL, beats = 4)
def drone (p: subsequence.PatternBuilder) -> None:

	"""Keep a fixed absolute D3 drone sounding across all sections."""

	p.note(DRONE_MIDI, beat = 0.0, duration = 3.85, velocity = 64)


if __name__ == "__main__":

	composition.render(bars = 16, filename = OUTPUT_MIDI, split_channels = False)
