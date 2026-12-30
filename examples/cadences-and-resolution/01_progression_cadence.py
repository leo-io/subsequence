"""Didactic example 01 - Progression.cadence tail substitution.

Demonstrates ``Progression.cadence(name)`` substituting the final two spans of
a progression while preserving their durations.  In A minor (with a harmonic-
minor major dominant ``E`` containing ``G#``):

- ``"strong"`` (authentic / perfect): ``V-i`` (``E -> Am``)
- ``"soft"`` (plagal): ``iv-i`` (``Dm -> Am``)
- ``"open"`` (half): ``iv-V`` (``Dm -> E``)
- ``"fakeout"`` (deceptive / interrupted): ``V-VI`` (``E -> F``)

Four 4-bar sections in A minor share the same ``Am F`` opening and contrast
each cadence tail with smooth voice leading, bass motion, and a sparse upper
resolution line.

Run: ``uv run python examples/cadences-and-resolution/01_progression_cadence.py``
Inputs: none.
Expected output: renders 16 bars to ``01_progression_cadence.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
BASS_CHANNEL = 2
LEAD_CHANNEL = 3

CADENCE_NAMES = ["strong", "soft", "open", "fakeout"]
SOURCE = subsequence.progression(["Am", "F", "C", "G"], beats=4)

composition = subsequence.Composition(bpm=92, key="A", scale="minor", seed=31)
composition.harmony(cycle_beats=4)
composition.form([subsequence.Section(name, bars=4) for name in CADENCE_NAMES], loop=True)

for name in CADENCE_NAMES:
	composition.section_chords(name, SOURCE.cadence(name))


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p, chord):

	"""Voice each section's cadential progression smoothly."""

	p.strum(chord, root=57, count=4, spacing=0.04, direction="low_to_high", velocity=(66, 84), legato=0.9)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p, chord):

	"""Outline the cadential bass root on beats 1 and 3.5."""

	low = chord.bass_note(48, octave_offset=-1)
	p.note(low, beat=0.0, velocity=(86, 98), duration=1.8)
	p.note(chord.root_note(48), beat=2.5, velocity=(72, 84), duration=1.1)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def cadence_bell (p, chord):

	"""Echo the chord's upper tones across the cadential arrival."""

	if p.section is not None and p.section.bar >= 2:
		p.arpeggio(chord, root=69, count=3, beat=1.0, span=2.5, spacing=0.5, velocity=(58, 76), direction="low_to_high")


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
