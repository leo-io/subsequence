"""Didactic example 02 - Section key and scale overrides with absolute pedal.

Focuses on ``Section(name, bars, energy=0.5, key=None, scale=None)``:

- ``name``: Identifier for each section in the ``Form``.
- ``bars``: Duration in bars (4 bars per section, 16 bars total).
- ``energy``: Section energy dial (held steady at ``0.5`` here to isolate
  tonal changes).
- ``key``: Optional tonal-centre override for key-relative material.
- ``scale``: Optional mode override for key-relative material.

One identical degree-based motif (degrees 1, 2, 3, 6, 7) repeats across four
sections while an absolute MIDI pedal note (C3 = 48) never moves:

1. ``C ionian``: C, D, E, A, B
2. ``C dorian``: C, D, D#, A, A# (lowered 3rd and 7th)
3. ``C phrygian``: C, C#, D#, G#, A# (lowered 2nd, 3rd, 6th, and 7th)
4. ``F ionian``: F, G, A, D, E (fixed mode, shifted tonic)

Renders 16 bars to ``02_section.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

MOTIF_CHANNEL = 1
PEDAL_CHANNEL = 2

PEDAL_MIDI = 48  # Absolute C3 pedal that never moves across sections.

# Shared degree-based motif: Degrees 1, 2, 3, 6, 7
motif = subsequence.Motif(
	events = [
		subsequence.MotifEvent(beat = b, pitch = subsequence.Degree(d), duration = dur, velocity = vel)
		for b, d, dur, vel in zip(
			[0.0, 0.75, 1.5, 2.25, 3.0],
			[1, 2, 3, 6, 7],
			[0.6, 0.6, 0.6, 0.6, 0.75],
			[96, 82, 88, 90, 84],
		)
	],
	length = 4.0,
)

# Verify exact realised MIDI pitch classes for each section's (key, scale).
expected_pitch_classes = {
	("C", "ionian"): [0, 2, 4, 9, 11],
	("C", "dorian"): [0, 2, 3, 9, 10],
	("C", "phrygian"): [0, 1, 3, 8, 10],
	("F", "ionian"): [5, 7, 9, 2, 4],
}

for (sec_key, sec_scale), expected_pcs in expected_pitch_classes.items():
	realised_pcs = [
		subsequence.intervals.scale_pitch_classes(
			subsequence.chords.key_name_to_pc(sec_key),
			sec_scale,
		)[ev.pitch.step - 1] % 12
		for ev in motif.events
	]
	assert realised_pcs == expected_pcs, (sec_key, sec_scale, realised_pcs, expected_pcs)

composition = subsequence.Composition(bpm = 114, key = "C", scale = "ionian", seed = 7)

form = subsequence.Form([
	subsequence.Section("c_ionian", bars = 4, energy = 0.5, key = "C", scale = "ionian"),
	subsequence.Section("c_dorian", bars = 4, energy = 0.5, key = "C", scale = "dorian"),
	subsequence.Section("c_phrygian", bars = 4, energy = 0.5, key = "C", scale = "phrygian"),
	subsequence.Section("f_ionian", bars = 4, energy = 0.5, key = "F", scale = "ionian"),
])
composition.form(form)


@composition.pattern(channel = MOTIF_CHANNEL, beats = 4)
def modal_motif (p: subsequence.PatternBuilder) -> None:

	"""Place the identical degree motif with fit=0.0 so section modes resolve purely."""

	p.motif(motif, root = 60, fit = 0.0)


@composition.pattern(channel = PEDAL_CHANNEL, beats = 4)
def fixed_pedal (p: subsequence.PatternBuilder) -> None:

	"""Play the fixed absolute MIDI pedal note regardless of section key or scale."""

	p.note(PEDAL_MIDI, beat = 0.0, duration = 3.75, velocity = 72)


if __name__ == "__main__":

	composition.render(bars = 16, filename = OUTPUT_MIDI, split_channels = False)
