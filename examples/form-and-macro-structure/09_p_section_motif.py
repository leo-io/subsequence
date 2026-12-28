"""Didactic example 09 - p.section_motif strict retrieval and dispatch.

Focuses on ``PatternBuilder.section_motif(part=None)``:

- ``part``: Optional part label matching ``composition.section_motifs()``.
- Returns ``Motif``, ``Phrase``, or ``None`` with **no fallback** across
  sections or parts.

Demonstrates consuming both a named part (``p.section_motif("lead")``) and the
unlabelled default (``p.section_motif()``) inside a single pattern, guarding
``if m is None: return`` for unbound sections, and dispatching
``isinstance(m, subsequence.Phrase)`` to ``p.phrase(m)`` versus ``p.motif(m)``.

Renders 16 bars to ``09_p_section_motif.mid``.
"""

import pathlib
import typing

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1

VERSE_DEFAULT = subsequence.Motif(
	[
		subsequence.MotifEvent(0.0, subsequence.Degree(1), velocity=70, duration=0.8),
		subsequence.MotifEvent(2.0, subsequence.Degree(3), velocity=68, duration=0.8),
	],
	length=4.0,
)

VERSE_LEAD = subsequence.Motif(
	[
		subsequence.MotifEvent(0.0, subsequence.Degree(1), velocity=88, duration=0.5),
		subsequence.MotifEvent(1.0, subsequence.Degree(3), velocity=84, duration=0.5),
		subsequence.MotifEvent(2.0, subsequence.Degree(5), velocity=90, duration=0.5),
		subsequence.MotifEvent(3.0, subsequence.Degree(3), velocity=80, duration=0.5),
	],
	length=4.0,
)

CHORUS_PHRASE = (
	VERSE_LEAD.transpose(steps=2)
	+ VERSE_LEAD.transpose(steps=4)
)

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
# "break" has no bindings at all - pattern rests cleanly.

seen_types: typing.Dict[str, str] = {}


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def dispatch_pattern (p: subsequence.PatternBuilder) -> None:

	"""Read lead and default bindings, resting cleanly when unbound."""

	default = p.section_motif()
	if default is not None:
		p.motif(default, root=48, fit=0.0)

	m = p.section_motif("lead")
	if m is None:
		if p.section is not None:
			seen_types[p.section.name] = "None"
		return

	if isinstance(m, subsequence.Phrase):
		if p.section is not None:
			seen_types[p.section.name] = "Phrase"
		p.phrase(m, root=60, fit=0.0)
	else:
		if p.section is not None:
			seen_types[p.section.name] = "Motif"
		p.motif(m, root=60, fit=0.0)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
	assert seen_types == {"verse": "Motif", "chorus": "Phrase", "break": "None"}
	print("dispatched types:", seen_types)
