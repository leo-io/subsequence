"""Didactic example 05 - comp.energy ramps and min_energy gating.

Demonstrates ``Composition.energy()`` overriding ``Section.energy`` with fixed
levels and linear ``(start, end)`` ramps, gating patterns cleanly through
``@composition.pattern(..., min_energy=...)``.

Renders 16 bars to ``05_comp_energy.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

BED_CHANNEL = 1
PULSE_CHANNEL = 2
LEAD_CHANNEL = 3

composition = subsequence.Composition(bpm=124, key="F", scale="minor", seed=33)
composition.form([
	subsequence.Section("intro", 4, energy=0.9),
	subsequence.Section("build", 4, energy=0.1),
	subsequence.Section("drop", 8, energy=0.2),
])
composition.energy({"intro": 0.25, "build": (0.2, 1.0), "drop": 0.9})
composition.section_chords("intro", subsequence.Progression.generate(style="aeolian_minor", bars=2, cadence="open", seed=31))
composition.section_chords(
	"build",
	subsequence.Progression.generate(style="aeolian_minor", bars=4, key="F", scale="minor", cadence="open", seed=32)
		.elaborate(depth=1, seed=32)
		.with_rhythm([4.0, 2.0, 2.0, 1.0, 1.0, 1.0, 1.0]),
)
composition.section_chords("drop", subsequence.Progression.generate(style="aeolian_minor", bars=4, cadence="strong", seed=33))


@composition.pattern(channel=BED_CHANNEL, beats=4, min_energy=0.2, voice_leading=True)
def bed (p, chord):

	"""Always active (energy >= 0.2), tracking harmonic changes inside the bar."""

	vel = round(48 + 26 * p.energy)
	# All chord changes fall on whole beats. Legato follows the next attack.
	previous = None
	for beat in range(int(p.bar_beats)):
		active = p.harmony.chord_at(beat) or chord
		if active != previous:
			p.strum(active, root=48, count=4, beat=beat, spacing=0.04, direction="low_to_high", velocity=(vel - 5, vel + 5), legato=1.0)
			previous = active


@composition.pattern(channel=PULSE_CHANNEL, beats=4, min_energy=0.5)
def pulse (p, chord):

	"""Enters mid-ramp during build and tracks per-beat bass roots."""

	for beat in (0.0, 1.0, 2.0, 3.0):
		active = p.harmony.chord_at(beat) if p.harmony is not None else chord
		low = (active or chord).bass_note(48, octave_offset=-1)
		p.note(low, beat=beat, velocity=(74, 88), duration=0.45)


@composition.pattern(channel=LEAD_CHANNEL, beats=4, min_energy=0.9)
def lead (p, chord):

	"""Enters on the final build bar and continues through the drop."""

	p.arpeggio(chord, root=60, count=4, beat=0.0, span=3.5, spacing=0.5, velocity=(76, 94), direction="low_to_high_and_back")


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
