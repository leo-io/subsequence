"""Didactic example 01 - Form and Section immutable structural values.

Demonstrates ``subsequence.Section(name, bars, energy, key, scale)`` and
``subsequence.Form(sections, key, scale)`` with form-tier tonal defaults and
reused section names carrying distinct energy and mode overrides.

Renders 16 bars to ``01_form.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
CHORD_CHANNEL = 2
BASS_CHANNEL = 3

FORM = subsequence.Form([
	subsequence.Section("a", 4, energy=0.35),
	subsequence.Section("b", 8, energy=0.88, key="E", scale="dorian"),
	subsequence.Section("a", 4, energy=0.72, key="G", scale="lydian"),
], key="C", scale="ionian")

LEAD_MOTIF = subsequence.Motif(
	[
		subsequence.MotifEvent(0.0, subsequence.Degree(1), velocity=84, duration=0.8),
		subsequence.MotifEvent(1.0, subsequence.Degree(3), velocity=80, duration=0.8),
		subsequence.MotifEvent(2.0, subsequence.Degree(5), velocity=88, duration=0.8),
		subsequence.MotifEvent(3.0, subsequence.Degree(6), velocity=82, duration=0.8),
	],
	length=4.0,
)

composition = subsequence.Composition(bpm=112, key="C", scale="ionian", seed=101)
composition.form(FORM, at_end="stop")
composition.section_chords("a", ["I", "vi", "IV", "V"])
composition.section_chords("b", ["i", "IV", "i", "VII"])


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def lead (p: subsequence.PatternBuilder) -> None:

	"""Scale velocity from p.energy as section keys and modes shift."""

	vel = round(56 + 40 * p.energy)
	p.motif(LEAD_MOTIF, root=60, velocity=(vel - 6, vel + 6), fit=0.0)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain warm voice-led section chords scaled by p.energy."""

	vel = round(48 + 26 * p.energy)
	p.strum(chord, root=48, count=4, spacing=0.04, direction="low_to_high", velocity=(vel - 5, vel + 5), legato=0.9)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each section chord with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(78, 90))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
