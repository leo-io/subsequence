"""Didactic example 02 - the Cadence vocabulary (cadence_formula).

Demonstrates ``subsequence.cadences.cadence_formula(name)`` returning a frozen
``Cadence(name, theory_name, formula, close_degree)`` descriptor for the four
canonical names (``"strong"``, ``"soft"``, ``"open"``, ``"fakeout"``) and
their theory aliases (``"authentic"``, ``"perfect"``, ``"plagal"``, ``"half"``,
``"deceptive"``, ``"interrupted"``).

Each section binds ``SOURCE.cadence(name)`` and closes its final bar with a
``Motif.generate(cadence=name)`` line landing on that cadence's
``close_degree``.

Renders 16 bars to ``02_cadence_names.mid``.
"""

import pathlib

import subsequence
import subsequence.cadences

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
BASS_CHANNEL = 2
LEAD_CHANNEL = 3

CADENCE_NAMES = ["strong", "soft", "open", "fakeout"]
SOURCE = subsequence.progression(["C", "Am", "F", "G"], beats=4)

composition = subsequence.Composition(bpm=100, key="C", scale="major", seed=52)
composition.harmony(cycle_beats=4)
composition.form([subsequence.Section(name, bars=4) for name in CADENCE_NAMES], loop=True)

for name in CADENCE_NAMES:
	composition.section_chords(name, SOURCE.cadence(name))

CLOSES = {
	name: subsequence.Motif.generate(
		rhythm=[0.0, 1.0, 2.0, 3.0],
		scale="major",
		cadence=name,
		velocities=(76, 94),
		durations=0.75,
		seed=7,
	)
	for name in CADENCE_NAMES
}


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain smooth four-voice harmony beneath each cadence close."""

	p.strum(chord, root=60, count=4, spacing=0.04, direction="low_to_high", velocity=(64, 80), legato=0.9)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, velocity=(84, 94), duration=3.0)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def lead (p: subsequence.PatternBuilder) -> None:

	"""Play the cadence's melodic close (fit=0.0 preserves close_degree)."""

	if p.section is not None and p.section.bar == p.section.bars - 1:
		close_info = subsequence.cadences.cadence_formula(p.section.name)
		vel_boost = 1.0 if close_info.close_degree == 1 else 0.92
		p.motif(CLOSES[p.section.name], root=72, fit=0.0).scale_velocities([vel_boost])


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
