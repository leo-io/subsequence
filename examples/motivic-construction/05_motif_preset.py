"""Didactic example 05 - Motif.preset world-rhythm timelines.

Focuses exclusively on ``Motif.preset()``:

- ``name``: Built-in world-rhythm name from ``_WORLD_RHYTHMS`` (e.g.
  ``"son_clave_3_2"``, ``"bossa_nova_clave"``).
- ``pitch``: Optional MIDI int or drum name. When omitted, defaults to the
  preset's General MIDI voice (``"claves"``, ``"side_stick"``, etc.).
- ``length``: Total cycle length in beats (default ``4.0``).
- ``velocities`` / ``durations`` / ``probabilities``: Scalar or parallel lists.

Note: In ``subsequence.motifs.Motif.preset()``, omitting ``pitch`` assigns
the preset's default GM drum voice name rather than leaving a pitch-free
skeleton. Passing an explicit MIDI int overrides that default voice.

Renders 16 bars to ``05_motif_preset.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CLAVE_CHANNEL = 1
BOSSA_CHANNEL = 2

composition = subsequence.Composition(bpm=118, key="C", scale="major", seed=42)
composition.harmony(style="pop_major", cycle_beats=4, key_pull=0.35)

# Default 4-beat presets with explicit MIDI pitches.
son_4 = subsequence.Motif.preset("son_clave_3_2", pitch=75, length=4.0, durations=0.15)
bossa_4 = subsequence.Motif.preset("bossa_nova_clave", pitch=37, length=4.0, durations=0.15)

# Default pitch uses the preset's built-in GM drum name.
son_default_voice = subsequence.Motif.preset("son_clave_3_2")
assert all(event.pitch == "claves" for event in son_default_voice.events)

# Override length=8.0, parallel velocities, and parallel durations.
son_8 = subsequence.Motif.preset(
	"son_clave_3_2",
	pitch=75,
	length=8.0,
	velocities=[112, 84, 96, 80, 104],
	durations=[0.25, 0.15, 0.2, 0.15, 0.3],
)
assert son_8.onsets() == [onset * 2.0 for onset in son_4.onsets()]
assert [event.velocity for event in son_8.events] == [112, 84, 96, 80, 104]
assert [event.duration for event in son_8.events] == [0.25, 0.15, 0.2, 0.15, 0.3]

# Distinct presets have distinct onset lists.
assert son_4.onsets() != bossa_4.onsets()


@composition.pattern(channel=CLAVE_CHANNEL, beats=4)
def son_part (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Alternate 4-beat and 8-beat son clave timelines."""

	_ = chord
	phase = p.cycle % 4

	if phase < 2:
		p.motif(son_4)
	elif phase == 2:
		p.motif(son_8.slice(0.0, 4.0))
	else:
		p.motif(son_8.slice(4.0, 8.0))


@composition.pattern(channel=BOSSA_CHANNEL, beats=4)
def bossa_part (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Play the bossa nova clave preset continuously for contrast."""

	_ = chord
	p.motif(bossa_4)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
