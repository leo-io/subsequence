"""Didactic example 02 - comp.form end modes and weighted graph forms.

Focuses on ``Composition.form()`` parameters:

- ``sections``: A ``Form``, ``List`` of sections / ``(name, bars)`` tuples,
  ``Iterator``, or weighted transition graph ``Dict`` of
  ``{name: (bars, [(next_name, weight), ...])}``.
- ``at_end``: Exact end modes for sequence forms:
  - ``"stop"``: Form finishes and ``p.section`` becomes ``None``.
  - ``"hold"``: Final section repeats indefinitely.
  - ``"loop"``: Restarts from the first section.
- ``loop``: ``loop=True`` is sugar for ``at_end="loop"``.
- ``start``: Starting section name for graph forms.
- ``key`` / ``scale``: Form-level tonal defaults.

Runs separate 16-bar passes over the same short 8-bar section list to verify
``"stop"``, ``"hold"``, ``"loop"``, and ``loop=True``, then renders a 16-bar
weighted graph form with ``start="intro"`` and form-level ``key``/``scale``.

Renders 16 bars to ``02_comp_form.mid``.
"""

import pathlib
import typing

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
CHORD_CHANNEL = 2

SHORT_SECTIONS = [
	subsequence.Section("intro", 4, energy=0.35),
	subsequence.Section("verse", 4, energy=0.75),
]

MOTIF = subsequence.Motif(
	[
		subsequence.MotifEvent(0.0, subsequence.Degree(1), velocity=88, duration=0.75),
		subsequence.MotifEvent(1.0, subsequence.Degree(3), velocity=80, duration=0.75),
		subsequence.MotifEvent(2.0, subsequence.Degree(5), velocity=86, duration=0.75),
		subsequence.MotifEvent(3.0, subsequence.Degree(4), velocity=78, duration=0.75),
	],
	length=4.0,
)


def trace_mode (
	*,
	at_end: str = "stop",
	loop: bool = False,
) -> typing.List[typing.Optional[str]]:

	"""Render 16 bars with the given end mode and record ``p.section`` per bar."""

	seen: typing.List[typing.Optional[str]] = []
	comp = subsequence.Composition(bpm=120, key="C", scale="ionian", seed=7)
	comp.form(SHORT_SECTIONS, loop=loop, at_end=at_end)
	comp.section_chords("intro", ["I", "IV"])
	comp.section_chords("verse", ["vi", "V"])

	@comp.pattern(channel=LEAD_CHANNEL, beats=4)
	def watcher (p: subsequence.PatternBuilder) -> None:

		"""Record the active section name on each bar."""

		seen.append(p.section.name if p.section is not None else None)
		if p.section is not None:
			p.motif(MOTIF, root=60, fit=0.0)

	comp.render(bars=16, filename=None, split_channels=False)
	return seen[:16]


stop_seen = trace_mode(at_end="stop")
hold_seen = trace_mode(at_end="hold")
loop_seen = trace_mode(at_end="loop")
loop_sugar_seen = trace_mode(loop=True)

assert stop_seen[:8] == ["intro"] * 4 + ["verse"] * 4
assert stop_seen[8:] == [None] * 8

assert hold_seen[:8] == ["intro"] * 4 + ["verse"] * 4
assert hold_seen[8:] == ["verse"] * 8

assert loop_seen == (["intro"] * 4 + ["verse"] * 4) * 2
assert loop_sugar_seen == loop_seen

# Weighted graph form with start="intro" and form-level key/scale.
GRAPH = {
	"intro": (4, [("verse", 1)]),
	"verse": (4, [("chorus", 2), ("verse", 1)]),
	"chorus": (4, [("verse", 1)]),
}

graph_seen: typing.List[typing.Optional[str]] = []
composition = subsequence.Composition(bpm=120, key="C", scale="ionian", seed=42)
composition.form(GRAPH, start="intro", key="D", scale="dorian")
composition.section_chords("intro", ["i", "VII"])
composition.section_chords("verse", ["i", "IV", "i", "VII"])
composition.section_chords("chorus", ["III", "VII", "i", "IV"])


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def lead (p: subsequence.PatternBuilder) -> None:

	"""Record graph section traversal and play a motif in the form key/scale."""

	graph_seen.append(p.section.name if p.section is not None else None)
	p.motif(MOTIF, root=60, velocity=int(65 + 30 * p.energy), fit=0.0)


@composition.pattern(channel=CHORD_CHANNEL, beats=4)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Hold the current section chord."""

	_ = p
	p.chord(chord, root=48, velocity=62, duration=3.8)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
	assert graph_seen[:4] == ["intro"] * 4
	assert len(graph_seen) >= 16
	print("graph traversal:", [graph_seen[i] for i in range(0, 16, 4)])
