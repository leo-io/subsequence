"""Higher-level musical composition example 07 - macro section plan.

Support: **Custom**. Integrates macro-form (``Form``, ``Section``),
conductor signal modulation, constrained harmony (``section_chords``,
``cadence="strong"``), and constrained melody (``section_motifs``,
``end_on=1``, ``fit=0.0``) into one 16-bar narrative arc.

Section plan (unequal bar lengths summing to 16):

- ``intro``: 2 bars (energy ``0.25``)
- ``theme``: 4 bars (energy ``0.55``)
- ``climax``: 6 bars (energy ``0.95``)
- ``coda``: 4 bars (energy ``0.30``, closes on tonic in melody and harmony)

Renders 16 bars to ``07_section_plan.mid`` and asserts total form bars == 16
and that the final bar resolves to the tonic (C / degree 1).
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
MELODY_CHANNEL = 2

SEED = 7
composition = subsequence.Composition(bpm=108, key="C", scale="major", seed=SEED)

# 4-section arc with unequal bar counts summing to 16.
arc = subsequence.Form([
	subsequence.Section("intro", bars=2, energy=0.25),
	subsequence.Section("theme", bars=4, energy=0.55),
	subsequence.Section("climax", bars=6, energy=0.95),
	subsequence.Section("coda", bars=4, energy=0.30),
])
assert arc.bars == 16
composition.form(arc)

# Conductor signal peaking in the climax section (bar 10 = beat 40).
composition.conductor.line("intensity_rise", start_val=0.2, end_val=1.0, duration_beats=40.0, start_beat=0.0)
composition.conductor.line("intensity_fall", start_val=1.0, end_val=0.25, duration_beats=24.0, start_beat=40.0)

# Constrained harmony per section; coda ends on a strong cadence (I).
intro_prog = subsequence.Progression.generate(
	style="functional_major", bars=2, beats=4.0, key="C", scale="major", seed=SEED,
)
theme_prog = subsequence.Progression.generate(
	style="functional_major", bars=4, beats=4.0, key="C", scale="major", seed=SEED + 1, end="V",
)
climax_prog = subsequence.Progression.generate(
	style="functional_major", bars=6, beats=4.0, key="C", scale="major", seed=SEED + 2, end="V",
	dominant_7th=0.8,
)
coda_prog = subsequence.Progression.generate(
	style="functional_major", bars=4, beats=4.0, key="C", scale="major", seed=SEED + 3, cadence="strong",
)

SECTION_PROGS = {
	"intro": intro_prog,
	"theme": theme_prog,
	"climax": climax_prog,
	"coda": coda_prog,
}
for name, prog in SECTION_PROGS.items():
	composition.section_chords(name, prog)

# Recurring motif family with final coda motif pinned to end on tonic (degree 1).
core_motif = subsequence.Motif.generate(
	rhythm=[0.0, 1.0, 2.0, 3.0],
	length=4.0,
	scale="major",
	pins={1: 1},
	seed=SEED,
)
coda_close = subsequence.Motif.generate(
	rhythm=[0.0, 1.0, 2.0, 3.0],
	length=4.0,
	scale="major",
	end_on=1,
	seed=SEED + 10,
)
assert coda_close.events[-1].pitch == subsequence.Degree(1)
assert coda_prog.events()[-1].chord.root_pc == 0  # C

composition.section_motifs("intro", core_motif, part="lead")
composition.section_motifs("theme", subsequence.Phrase.develop(core_motif, bars=4, plan=["a", "a", "b", "c"], seed=SEED), part="lead")
composition.section_motifs("climax", subsequence.Phrase.develop(core_motif.transpose(steps=2), bars=6, plan=["a", "b", "a", "b", "c", "d"], seed=SEED), part="lead")
composition.section_motifs("coda", subsequence.Phrase([core_motif, core_motif.answer(to=5), core_motif, coda_close]), part="lead")


@composition.pattern(channel=CHORD_CHANNEL, beats=4)
def arc_harmony (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Render each section's harmonic progression with conductor-scaled velocity."""

	sec = p.section.name if p.section is not None else "intro"
	prog = SECTION_PROGS[sec]
	span, _, _ = prog.span_at(p.bar * 4.0)
	intensity = p.signal("intensity_rise") if p.bar < 10 else p.signal("intensity_fall")
	vel = int(round(58 + 30 * intensity))
	for tone in span.tones(root=48, count=4):
		p.note(tone, beat=0.0, velocity=vel, duration=3.7)


@composition.pattern(channel=MELODY_CHANNEL, beats=4)
def arc_melody (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Play each section's motif/phrase with fit=0.0 so pinned degrees stay exact."""

	value = p.section_motif("lead")
	if value is None:
		return

	intensity = p.signal("intensity_rise") if p.bar < 10 else p.signal("intensity_fall")
	root = 72 if intensity > 0.7 else 60
	vel = int(round(72 + 28 * intensity))

	if isinstance(value, subsequence.Phrase):
		p.phrase(value, root=root, velocity=vel, fit=0.0, align="section")
	else:
		p.motif(value, root=root, velocity=vel, fit=0.0)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
