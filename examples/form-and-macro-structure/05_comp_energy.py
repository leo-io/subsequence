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
composition.section_chords("intro", ["i", "VI"])
composition.section_chords("build", ["iv", "V"])
composition.section_chords("drop", ["i", "VI", "III", "VII"])


@composition.pattern(channel=BED_CHANNEL, beats=4, min_energy=0.2, voice_leading=True)
def bed (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Always active (energy >= 0.2), swelling through the build ramp."""

	vel = round(48 + 26 * p.energy)
	p.strum(chord, root=48, count=4, spacing=0.04, direction="low_to_high", velocity=(vel - 5, vel + 5), legato=0.9)


@composition.pattern(channel=PULSE_CHANNEL, beats=4, min_energy=0.5)
def pulse (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Enters mid-ramp during build and drives the drop in the bass."""

	low = chord.bass_note(48, octave_offset=-1)
	p.repeat(low, spacing=1.0, velocity=(74, 88), duration=0.45)


@composition.pattern(channel=LEAD_CHANNEL, beats=4, min_energy=0.9)
def lead (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Enters cleanly at the 0.9 drop threshold."""

	p.arpeggio(chord, root=60, count=4, beat=0.0, span=3.5, spacing=0.5, velocity=(76, 94), direction="low_to_high_and_back")


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
