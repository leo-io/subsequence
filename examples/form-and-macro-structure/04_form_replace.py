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

ORIGINAL_FORM = subsequence.Form([
	subsequence.Section("intro", 4, energy=0.3),
	subsequence.Section("verse", 6, energy=0.5),
	subsequence.Section("chorus", 6, energy=0.8),
])
EDITED_FORM = (
	ORIGINAL_FORM
	.replace(2, bars=8)
	.insert(2, subsequence.Section("break", 2, energy=0.25))
	.with_energy({"verse": 0.4, "chorus": 0.95})
)

composition = subsequence.Composition(bpm=118, key="C", scale="ionian", seed=21)
composition.form(EDITED_FORM, at_end="stop")
SECTION_BARS = {sec.name: sec.bars for sec in EDITED_FORM.sections}
composition.section_chords("intro", subsequence.Progression.generate(style="functional_major", bars=SECTION_BARS["intro"], cadence="open", seed=21))
composition.section_chords("break", subsequence.Progression.generate(style="functional_major", bars=SECTION_BARS["break"], cadence="open", seed=22))
composition.section_chords("verse", subsequence.Progression.generate(style="functional_major", bars=SECTION_BARS["verse"], cadence="open", seed=23))
composition.section_chords("chorus", subsequence.Progression.generate(style="functional_major", bars=SECTION_BARS["chorus"], cadence="strong", seed=24))

MOTIF = subsequence.Motif.generate(
	rhythm=subsequence.Motif.euclidean(5, 8, pitch=1, length=4.0).onsets(),
	scale="ionian",
	contour="arch",
	durations=0.55,
	seed=21,
)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def lead (p):

	"""Scale motif accents from each edited section's energy payload."""

	p.motif(MOTIF, root=60, fit=0.0)
	p.scale_velocities([0.6 + 0.5 * p.energy])


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p, chord):

	"""Sustain warm chords dynamically tracking the edited form."""

	vel = round(46 + 30 * p.energy)
	p.strum(chord, root=48, count=4, spacing=0.04, direction="low_to_high", velocity=(vel - 5, vel + 5), legato=0.9)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p, chord):

	"""Adapt bass density and articulation to energy and section progress."""

	progress = p.section.progress if p.section else 0.0
	pulses = 2 + round(p.energy * 2 + progress)
	dur = round(0.9 - 0.4 * p.energy, 2)
	p.euclidean(chord.bass_note(48, octave_offset=-1), min(pulses, 6), velocity=(76, 92), duration=dur)


if __name__ == "__main__":

	composition.render(bars=EDITED_FORM.bars, filename=OUTPUT_MIDI, split_channels=False)
