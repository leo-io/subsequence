"""Didactic example 04 - Form.replace, Form.insert, and Form.with_energy.

Demonstrates immutable 1-based structural edits on ``subsequence.Form``:
replacing a section length, inserting a break section, and updating energy
profiles with ``with_energy()``.

Renders 20 bars to ``04_form_replace.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
CHORD_CHANNEL = 2
BASS_CHANNEL = 3

F1 = subsequence.Form([
	subsequence.Section("intro", 4, energy=0.3),
	subsequence.Section("verse", 6, energy=0.5),
	subsequence.Section("chorus", 6, energy=0.8),
])
F4 = (
	F1
	.replace(2, bars=8)
	.insert(2, subsequence.Section("break", 2, energy=0.25))
	.with_energy({"verse": 0.4, "chorus": 0.95})
)

composition = subsequence.Composition(bpm=118, key="C", scale="ionian", seed=21)
composition.form(F4, at_end="stop")
composition.section_chords("intro", ["I", "IV"])
composition.section_chords("break", ["vi", "IV"])
composition.section_chords("verse", ["I", "V", "vi", "IV"])
composition.section_chords("chorus", ["IV", "V", "I", "vi"])

MOTIF = subsequence.Motif(
	[
		subsequence.MotifEvent(0.0, subsequence.Degree(1), velocity=82, duration=0.8),
		subsequence.MotifEvent(1.0, subsequence.Degree(3), velocity=78, duration=0.8),
		subsequence.MotifEvent(2.0, subsequence.Degree(5), velocity=86, duration=0.8),
		subsequence.MotifEvent(3.0, subsequence.Degree(3), velocity=76, duration=0.8),
	],
	length=4.0,
)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def lead (p: subsequence.PatternBuilder) -> None:

	"""Scale velocity from each edited section's energy payload."""

	vel = round(54 + 44 * p.energy)
	p.motif(MOTIF, root=60, velocity=(vel - 6, vel + 6), fit=0.0)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain warm chords dynamically tracking the edited form."""

	vel = round(46 + 30 * p.energy)
	p.strum(chord, root=48, count=4, spacing=0.04, direction="low_to_high", velocity=(vel - 5, vel + 5), legato=0.9)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(78, 90))


if __name__ == "__main__":

	composition.render(bars=F4.bars, filename=OUTPUT_MIDI, split_channels=False)
