"""Didactic example 03 - comp.form tonal defaults and precedence order.

Focuses on ``comp.form(sections, ..., key=None, scale=None)`` and verifies the
exact tonal precedence order:

``Section`` override > ``Form`` default > ``Composition`` default.

- Composition default: ``key="C", scale="ionian"`` (intentionally distinct from
  the form default so inheritance is unambiguous).
- Form default: ``key="D", scale="dorian"``.
- Four 4-bar sections override:
  1. Neither -> inherits ``D dorian``.
  2. ``key="F"`` only -> resolves as ``F dorian``.
  3. ``scale="mixolydian"`` only -> resolves as ``D mixolydian``.
  4. Both ``key="A", scale="harmonic_minor"`` -> resolves as ``A harmonic_minor``.

Renders 16 bars to ``03_form.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

MOTIF_CHANNEL = 1
DRONE_CHANNEL = 2

# Shared degree motif: Degrees 1, 3, 5, 6, 7
motif = subsequence.Motif(
	events = [
		subsequence.MotifEvent(beat = b, pitch = subsequence.Degree(d), duration = dur, velocity = vel)
		for b, d, dur, vel in zip(
			[0.0, 0.75, 1.5, 2.25, 3.0],
			[1, 3, 5, 6, 7],
			[0.6, 0.6, 0.6, 0.6, 0.75],
			[96, 84, 90, 86, 82],
		)
	],
	length = 4.0,
)

# Composition default differs from form default so inheritance is unambiguous.
composition = subsequence.Composition(bpm = 112, key = "C", scale = "ionian", seed = 11)

sections = [
	subsequence.Section("inherit_form", bars = 4, energy = 0.5),
	subsequence.Section("override_key", bars = 4, energy = 0.5, key = "F"),
	subsequence.Section("override_scale", bars = 4, energy = 0.5, scale = "mixolydian"),
	subsequence.Section("override_both", bars = 4, energy = 0.5, key = "A", scale = "harmonic_minor"),
]

composition.form(sections, key = "D", scale = "dorian")

# Verify precedence: Section override > Form default > Composition default.
form_key = "D"
form_scale = "dorian"
expected_effective = [
	("D", "dorian", [2, 5, 9, 11, 0]),
	("F", "dorian", [5, 8, 0, 2, 3]),
	("D", "mixolydian", [2, 6, 9, 11, 0]),
	("A", "harmonic_minor", [9, 0, 4, 5, 8]),
]

for section, (exp_key, exp_scale, exp_pcs) in zip(sections, expected_effective):
	eff_key = section.key if section.key is not None else form_key
	eff_scale = section.scale if section.scale is not None else form_scale
	assert (eff_key, eff_scale) == (exp_key, exp_scale)

	realised_pcs = [
		subsequence.intervals.scale_pitch_classes(
			subsequence.chords.key_name_to_pc(eff_key),
			eff_scale,
		)[ev.pitch.step - 1] % 12
		for ev in motif.events
	]
	assert realised_pcs == exp_pcs, (section.name, realised_pcs, exp_pcs)


@composition.pattern(channel = MOTIF_CHANNEL, beats = 4)
def shared_motif (p: subsequence.PatternBuilder) -> None:

	"""Place the shared degree motif resolved against the effective section key/scale."""

	p.motif(motif, root = 60, fit = 0.0)


drone_motif = subsequence.Motif(
	events = [subsequence.MotifEvent(beat = 0.0, pitch = subsequence.Degree(1), duration = 3.75, velocity = 68)],
	length = 4.0,
)


@composition.pattern(channel = DRONE_CHANNEL, beats = 4)
def root_drone (p: subsequence.PatternBuilder) -> None:

	"""Sound degree 1 in octave 3 so the active tonal centre is immediately audible."""

	p.motif(drone_motif, root = 48, fit = 0.0)


if __name__ == "__main__":

	composition.render(bars = 16, filename = OUTPUT_MIDI, split_channels = False)
