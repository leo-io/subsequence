"""Higher-level musical composition example 07 - macro section plan.

Integrates ``Form``, unequal-length ``Section`` values summing to 16 bars,
conductor intensity curves, generated section progressions, and developed
motifs pinned to close on the tonic in the coda.

Renders 16 bars to ``07_section_plan.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
MELODY_CHANNEL = 2
BASS_CHANNEL = 3

SEED = 7
composition = subsequence.Composition(bpm=108, key="C", scale="major", seed=SEED)
composition.form(subsequence.Form([
	subsequence.Section("intro", bars=2, energy=0.25),
	subsequence.Section("theme", bars=4, energy=0.55),
	subsequence.Section("climax", bars=6, energy=0.95),
	subsequence.Section("coda", bars=4, energy=0.30),
]))
composition.conductor.line("intensity_rise", start_val=0.2, end_val=1.0, duration_beats=40.0, start_beat=0.0)
composition.conductor.line("intensity_fall", start_val=1.0, end_val=0.25, duration_beats=24.0, start_beat=40.0)

composition.section_chords("intro", subsequence.Progression.generate(style="functional_major", bars=2, beats=4.0, key="C", scale="major", seed=SEED))
composition.section_chords("theme", subsequence.Progression.generate(style="functional_major", bars=4, beats=4.0, key="C", scale="major", seed=SEED + 1, end="V"))
composition.section_chords("climax", subsequence.Progression.generate(style="functional_major", bars=6, beats=4.0, key="C", scale="major", seed=SEED + 2, end="V", dominant_7th=0.8))
composition.section_chords("coda", subsequence.Progression.generate(style="functional_major", bars=4, beats=4.0, key="C", scale="major", seed=SEED + 3, cadence="strong"))

CORE_MOTIF = subsequence.Motif.generate(rhythm=[0.0, 1.0, 2.0, 3.0], length=4.0, scale="major", pins={1: 1}, seed=SEED)
CODA_CLOSE = subsequence.Motif.generate(rhythm=[0.0, 1.0, 2.0, 3.0], length=4.0, scale="major", end_on=1, seed=SEED + 10)

composition.section_motifs("intro", CORE_MOTIF, part="lead")
composition.section_motifs("theme", subsequence.Phrase.develop(CORE_MOTIF, bars=4, plan=["a", "a", "b", "c"], seed=SEED), part="lead")
composition.section_motifs("climax", subsequence.Phrase.develop(CORE_MOTIF.transpose(steps=2), bars=6, plan=["a", "b", "a", "b", "c", "d"], seed=SEED), part="lead")
composition.section_motifs("coda", subsequence.Phrase([CORE_MOTIF, CORE_MOTIF.answer(to=5), CORE_MOTIF, CODA_CLOSE]), part="lead")


def _intensity (p: subsequence.PatternBuilder) -> float:

	"""Read the active conductor intensity curve."""

	return p.signal("intensity_rise") if p.bar < 10 else p.signal("intensity_fall")


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def arc_harmony (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Render each section's harmonic arc with intensity-scaled warmth."""

	vel = round(52 + 30 * _intensity(p))
	p.strum(chord, root=48, count=4, spacing=0.04, direction="low_to_high", velocity=(vel - 5, vel + 5), legato=0.92)


@composition.pattern(channel=MELODY_CHANNEL, beats=4)
def arc_melody (p: subsequence.PatternBuilder) -> None:

	"""Play each section's thematic motif or phrase with fit=0.0."""

	value = p.section_motif("lead")
	if value is None:
		return

	intensity = _intensity(p)
	root = 72 if intensity > 0.7 else 60
	vel = round(68 + 28 * intensity)

	if isinstance(value, subsequence.Phrase):
		p.phrase(value, root=root, velocity=(vel - 6, vel + 6), fit=0.0, align="section")
	else:
		p.motif(value, root=root, velocity=(vel - 6, vel + 6), fit=0.0)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar of the narrative arc with chord.bass_note()."""

	vel = round(74 + 20 * _intensity(p))
	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.1, velocity=(vel - 5, vel + 5))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
