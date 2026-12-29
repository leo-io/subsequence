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

VERSE_DEFAULT = subsequence.Motif([
	subsequence.MotifEvent(0.0, subsequence.Degree(1), velocity=68, duration=0.8),
	subsequence.MotifEvent(2.0, subsequence.Degree(3), velocity=64, duration=0.8),
], length=4.0)
VERSE_LEAD = subsequence.Motif([
	subsequence.MotifEvent(0.0, subsequence.Degree(1), velocity=86, duration=0.5),
	subsequence.MotifEvent(1.0, subsequence.Degree(3), velocity=80, duration=0.5),
	subsequence.MotifEvent(2.0, subsequence.Degree(5), velocity=88, duration=0.5),
	subsequence.MotifEvent(3.0, subsequence.Degree(3), velocity=78, duration=0.5),
], length=4.0)
CHORUS_PHRASE = VERSE_LEAD.transpose(steps=2) + VERSE_LEAD.transpose(steps=4)

composition = subsequence.Composition(bpm=118, key="A", scale="minor", seed=77)
composition.form([
	subsequence.Section("verse", 4, energy=0.5),
	subsequence.Section("chorus", 8, energy=0.85),
	subsequence.Section("break", 4, energy=0.3),
], at_end="stop")
composition.section_chords("verse", ["i", "VII"])
composition.section_chords("chorus", ["VI", "VII", "i", "i"])
composition.section_chords("break", ["iv", "V"])
composition.section_motifs("verse", VERSE_DEFAULT)
composition.section_motifs("verse", VERSE_LEAD, part="lead")
composition.section_motifs("chorus", CHORUS_PHRASE, part="lead")


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def dispatch_pattern (p: subsequence.PatternBuilder) -> None:

	"""Read lead and default bindings, resting cleanly during unbound 'break'."""

	default = p.section_motif()
	if default is not None:
		p.motif(default, root=48, fit=0.0)

	m = p.section_motif("lead")
	if m is None:
		return

	if isinstance(m, subsequence.Phrase):
		p.phrase(m, root=60, fit=0.0)
	else:
		p.motif(m, root=60, fit=0.0)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Hold gentle A-minor harmony across all three sections."""

	p.chord(chord, root=48, count=3, velocity=(46, 58), legato=0.92)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
