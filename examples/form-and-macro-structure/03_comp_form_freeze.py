"""Didactic example 03 - comp.form_freeze non-destructive graph capture.

Focuses on ``Composition.form_freeze(sections=None)``:

- ``sections``: Optional number of sections to freeze. Graphs without terminal
  sections require an explicit ``sections=`` integer.
- Clones the live form state (including RNG state) so freezing does **not**
  advance the live graph.
- Calling ``form_freeze()`` on a non-graph form (list or ``Form``) raises
  ``ValueError``.

Binds a seeded weighted graph form, calls ``f4 = comp.form_freeze(sections=4)``
and ``f8 = comp.form_freeze(sections=8)``, asserts ``f4`` matches the first 4
sections of ``f8``, and confirms the live graph plays the same untouched path.

Renders 16 bars to ``03_comp_form_freeze.mid``.
"""

import pathlib
import typing

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
CHORD_CHANNEL = 2

GRAPH = {
	"intro": (4, [("verse", 1)]),
	"verse": (4, [("chorus", 3), ("bridge", 1)]),
	"chorus": (4, [("verse", 2), ("bridge", 1)]),
	"bridge": (4, [("chorus", 1)]),
}

composition = subsequence.Composition(bpm=118, key="A", scale="minor", seed=99)
composition.form(GRAPH, start="intro")

f4 = composition.form_freeze(sections=4)
f8 = composition.form_freeze(sections=8)

assert len(f4) == 4
assert len(f8) == 8
assert f4.sections == f8.sections[:4]
assert f4.sections[0].name == "intro"

# Calling form_freeze() on a non-graph (list/Form) raises ValueError.
non_graph = subsequence.Composition(bpm=118, key="A", scale="minor", seed=99)
non_graph.form([("intro", 4), ("verse", 4)])
try:
	non_graph.form_freeze(sections=2)
except ValueError:
	pass
else:
	raise AssertionError("Expected form_freeze() on a list form to raise ValueError")

composition.section_chords("intro", ["i", "VI"])
composition.section_chords("verse", ["i", "iv", "VII", "III"])
composition.section_chords("chorus", ["VI", "VII", "i", "i"])
composition.section_chords("bridge", ["iv", "V", "iv", "V"])

MOTIF = subsequence.Motif(
	[
		subsequence.MotifEvent(0.0, subsequence.Degree(1), velocity=86, duration=0.8),
		subsequence.MotifEvent(1.0, subsequence.Degree(3), velocity=82, duration=0.8),
		subsequence.MotifEvent(2.0, subsequence.Degree(5), velocity=90, duration=0.8),
		subsequence.MotifEvent(3.0, subsequence.Degree(4), velocity=80, duration=0.8),
	],
	length=4.0,
)

live_sections: typing.List[str] = []


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def lead (p: subsequence.PatternBuilder) -> None:

	"""Record the live section order and play the motif."""

	if p.section is not None:
		live_sections.append(p.section.name)
	p.motif(MOTIF, root=60, fit=0.0)


@composition.pattern(channel=CHORD_CHANNEL, beats=4)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Hold the current chord."""

	_ = p
	p.chord(chord, root=48, velocity=60, duration=3.8)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
	live_four = [live_sections[i] for i in range(0, 16, 4)]
	frozen_four = [section.name for section in f4.sections]
	assert live_four == frozen_four
	print("frozen 4:", frozen_four)
	print("frozen 8:", [section.name for section in f8.sections])
