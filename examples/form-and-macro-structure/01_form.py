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

LEAD_MOTIF = subsequence.Motif.generate(
	rhythm=subsequence.Motif.euclidean(5, 8, pitch=1, length=4.0).onsets(),
	contour="ascending",
	durations=0.55,
	seed=101,
)

composition = subsequence.Composition(bpm=112, key="C", scale="ionian", seed=101)
composition.form(FORM, at_end="stop")
composition.section_chords("a", subsequence.Progression.generate(style="functional_major", bars=4, cadence="strong", seed=101))
composition.section_chords("b", subsequence.Progression.generate(style="dorian_minor", bars=4, seed=102))


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def lead (p):

	"""Scale velocity from p.energy as section keys and modes shift."""

	vel = round(56 + 40 * p.energy)
	p.motif(LEAD_MOTIF, root=60, velocity=(vel - 6, vel + 6), fit=0.0)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p, chord):

	"""Sustain warm voice-led section chords scaled by p.energy."""

	vel = round(48 + 26 * p.energy)
	p.strum(chord, root=48, count=4, spacing=0.04, direction="low_to_high", velocity=(vel - 5, vel + 5), legato=0.9)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p, chord):

	"""Scale bass density, velocity, and articulation from p.energy."""

	pulses = 2 if p.energy < 0.5 else (3 if p.energy < 0.8 else 5)
	vel = round(68 + 28 * p.energy)
	dur = round(0.85 - 0.35 * p.energy, 2)
	p.euclidean(chord.bass_note(48, octave_offset=-1), pulses, velocity=(vel - 6, vel + 6), duration=dur)


if __name__ == "__main__":

	composition.render(bars=FORM.bars, filename=OUTPUT_MIDI, split_channels=False)
