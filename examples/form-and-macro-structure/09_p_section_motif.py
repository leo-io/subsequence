"""Didactic example 09 - p.section_motif strict retrieval and dispatch.

Demonstrates ``PatternBuilder.section_motif(part=None)`` retrieving both named
and default bindings with no cross-section fallback, dispatching ``Phrase`` to
``p.phrase()`` and ``Motif`` to ``p.motif()``.

Renders 16 bars to ``09_p_section_motif.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
CHORD_CHANNEL = 2

VERSE_DEFAULT = subsequence.Motif.generate(
	rhythm=[0, 2], scale="minor",
	durations=0.8, seed=78,
)
VERSE_LEAD = subsequence.Motif.generate(
	rhythm=subsequence.Motif.euclidean(5, 8, pitch=1, length=4.0).onsets(),
	scale="minor",
	contour="arch",
	durations=0.5,
	seed=77,
)
CHORUS_PHRASE = VERSE_LEAD.vary(notes=2, seed=79) + VERSE_LEAD.answer(to=1)

composition = subsequence.Composition(bpm=118, key="A", scale="minor", seed=77)
composition.form([
	subsequence.Section("verse", 4, energy=0.5),
	subsequence.Section("chorus", 8, energy=0.85),
	subsequence.Section("break", 4, energy=0.3),
], at_end="stop")
composition.section_chords("verse", subsequence.Progression.generate(style="aeolian_minor", bars=4, cadence="open", seed=77))
composition.section_chords("chorus", subsequence.Progression.generate(style="aeolian_minor", bars=4, cadence="strong", seed=78))
composition.section_chords("break", subsequence.Progression.generate(style="aeolian_minor", bars=2, cadence="open", seed=79))
composition.section_motifs("verse", VERSE_DEFAULT)
composition.section_motifs("verse", VERSE_LEAD, part="lead")
composition.section_motifs("chorus", CHORUS_PHRASE, part="lead")


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def dispatch_pattern (p):

	"""Read lead and default bindings, resting cleanly during unbound 'break'."""

	vel = round(62 + 32 * p.energy)
	default = p.section_motif()
	if default is not None:
		p.motif(default, root=48, velocity=(vel - 14, vel - 4), fit=0.0)

	m = p.section_motif("lead")
	if m is None:
		return

	if isinstance(m, subsequence.Phrase):
		p.phrase(m, root=60, velocity=(vel - 6, vel + 6), fit=0.0)
	else:
		p.motif(m, root=60, velocity=(vel - 6, vel + 6), fit=0.0)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p, chord):

	"""Hold gentle A-minor harmony scaled by p.energy across all three sections."""

	vel = round(38 + 26 * p.energy)
	p.chord(chord, root=48, count=3, velocity=(vel - 6, vel + 6), legato=0.92)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
