"""Didactic example 08 - comp.section_motifs per-section thematic bindings.

Focuses on ``Composition.section_motifs(section_name, value, part=None)``:

- ``section_name``: Name of the section receiving the binding.
- ``value``: A ``Motif`` or ``Phrase`` object.
- ``part``: Optional instrumental role label (``None`` for the default
  unlabelled binding).

Binds a default motif (``part=None``) and two named parts (``"lead"``,
``"bass"``) to ``"verse"``, then binds a different ``Phrase`` for
``part="lead"`` in ``"chorus"`` while leaving ``"bass"`` unbound in
``"chorus"``.

Renders 16 bars to ``08_comp_section_motifs.mid``.
"""

import pathlib
import typing

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
BASS_CHANNEL = 2
DEFAULT_CHANNEL = 3

VERSE_DEFAULT = subsequence.Motif(
	[
		subsequence.MotifEvent(0.0, subsequence.Degree(1), velocity=72, duration=0.8),
		subsequence.MotifEvent(2.0, subsequence.Degree(5), velocity=70, duration=0.8),
	],
	length=4.0,
)

VERSE_LEAD = subsequence.Motif(
	[
		subsequence.MotifEvent(0.0, subsequence.Degree(3), velocity=88, duration=0.5),
		subsequence.MotifEvent(1.0, subsequence.Degree(5), velocity=84, duration=0.5),
		subsequence.MotifEvent(2.0, subsequence.Degree(6), velocity=90, duration=0.5),
		subsequence.MotifEvent(3.0, subsequence.Degree(5), velocity=82, duration=0.5),
	],
	length=4.0,
)

VERSE_BASS = subsequence.Motif(
	[
		subsequence.MotifEvent(0.0, subsequence.Degree(1), velocity=96, duration=1.5),
		subsequence.MotifEvent(2.0, subsequence.Degree(1), velocity=90, duration=1.5),
	],
	length=4.0,
)

CHORUS_LEAD_BAR1 = subsequence.Motif(
	[
		subsequence.MotifEvent(0.0, subsequence.Degree(5), velocity=94, duration=0.5),
		subsequence.MotifEvent(1.0, subsequence.Degree(8), velocity=98, duration=0.5),
		subsequence.MotifEvent(2.0, subsequence.Degree(7), velocity=92, duration=0.5),
		subsequence.MotifEvent(3.0, subsequence.Degree(5), velocity=88, duration=0.5),
	],
	length=4.0,
)
CHORUS_LEAD_BAR2 = CHORUS_LEAD_BAR1.transpose(steps=1)
CHORUS_LEAD = CHORUS_LEAD_BAR1 + CHORUS_LEAD_BAR2

composition = subsequence.Composition(bpm=120, key="C", scale="ionian", seed=66)
composition.form([
	subsequence.Section("verse", 8, energy=0.5),
	subsequence.Section("chorus", 8, energy=0.9),
], at_end="stop")

composition.section_chords("verse", ["I", "vi", "IV", "V"])
composition.section_chords("chorus", ["IV", "V", "I", "vi"])

# Bind default + named parts on "verse".
composition.section_motifs("verse", VERSE_DEFAULT)
composition.section_motifs("verse", VERSE_LEAD, part="lead")
composition.section_motifs("verse", VERSE_BASS, part="bass")

# Rebind "lead" with a Phrase on "chorus"; leave "bass" and default unbound.
composition.section_motifs("chorus", CHORUS_LEAD, part="lead")

bass_seen: typing.Dict[str, bool] = {"verse": False, "chorus": False}


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def lead (p: subsequence.PatternBuilder) -> None:

	"""Play the section-bound lead Motif or Phrase."""

	m = p.section_motif("lead")
	if m is None:
		return
	if isinstance(m, subsequence.Phrase):
		p.phrase(m, root=60, fit=0.0)
	else:
		p.motif(m, root=60, fit=0.0)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder) -> None:

	"""Play the bass binding only in sections where it is explicitly bound."""

	m = p.section_motif("bass")
	if m is None:
		return
	if p.section is not None and p.section.name in bass_seen:
		bass_seen[p.section.name] = True
	p.motif(m, root=36, fit=0.0)


@composition.pattern(channel=DEFAULT_CHANNEL, beats=4)
def default_part (p: subsequence.PatternBuilder) -> None:

	"""Play the unlabelled (part=None) binding."""

	m = p.section_motif()
	if m is None:
		return
	p.motif(m, root=72, fit=0.0)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
	assert bass_seen["verse"] is True
	assert bass_seen["chorus"] is False
