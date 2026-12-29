"""Didactic example 10 - su.constrained_walk graph-based melodic sequences.

Demonstrates ``subsequence.sequence_utils.constrained_walk()`` over a weighted
C-minor pitch graph with structural ``pins``, ``end``, ``avoid``, and a custom
``weight_modifier`` that discourages immediate repeats and favours stepwise
reversal after skips.

Four sections walk opening, answering, climax, and resolution phrases over
voice-led C-minor harmony and bass.

Renders 16 bars to ``10_su_constrained_walk.mid``.
"""

import pathlib
import typing

import subsequence
import subsequence.sequence_utils as su
import subsequence.weighted_graph as wg

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
CHORD_CHANNEL = 2
BASS_CHANNEL = 3

composition = subsequence.Composition(bpm=116, key="C", scale="minor", seed=88)
composition.form([
	subsequence.Section("opening", bars=4),
	subsequence.Section("answer", bars=4),
	subsequence.Section("climax", bars=4),
	subsequence.Section("resolution", bars=4),
], loop=True)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)

SCALE_PITCHES = [60, 62, 63, 65, 67, 68, 70, 72, 74, 75, 77, 79]


def _build_graph (pitches: typing.Sequence[int]) -> wg.WeightedGraph[int]:

	"""Build a weighted pitch-transition graph with steps, thirds, and anchors."""

	graph: wg.WeightedGraph[int] = wg.WeightedGraph()
	for idx, src in enumerate(pitches):
		for offset in (-1, 1):
			if 0 <= idx + offset < len(pitches):
				graph.add_transition(src, pitches[idx + offset], weight=8, label="step")
		for offset in (-2, 2):
			if 0 <= idx + offset < len(pitches):
				graph.add_transition(src, pitches[idx + offset], weight=3, label="third")
		for anchor in (60, 67, 72):
			if anchor != src and anchor in pitches:
				graph.add_transition(src, anchor, weight=2, label="anchor")
	return graph


MELODIC_GRAPH = _build_graph(SCALE_PITCHES)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def constrained_graph_melody (p: subsequence.PatternBuilder) -> None:

	"""Walk a 16-note constrained path tailored to the current form section."""

	recent: typing.List[int] = []

	def record_source (source: int) -> None:

		"""Track recent nodes for the weight modifier."""

		recent.append(source)
		if len(recent) > 4:
			recent.pop(0)

	def modifier (source: int, target: int, weight: int) -> float:

		"""Penalise repeats and encourage stepwise reversal after skips."""

		_ = weight
		mult = 0.35 ** sum(1 for h in recent if h == target)
		if len(recent) >= 2 and abs(source - recent[-2]) > 3 and (source - recent[-2]) * (target - source) < 0:
			if MELODIC_GRAPH.get_label(source, target) == "step":
				mult *= 2.5
		return mult

	sec = p.section.name if p.section is not None else "opening"
	if sec == "opening":
		start, pins, end, avoid = 60, {5: 63, 9: 67, 13: 68}, 67, {74, 75, 77, 79}
	elif sec == "answer":
		start, pins, end, avoid = 60, {5: 67, 9: 72, 13: 65}, 60, {68, 77, 79}
	elif sec == "climax":
		start, pins, end, avoid = 60, {5: 70, 11: 79}, 72, set()
	else:
		start, pins, end, avoid = 79, {5: 72, 9: 67, 13: 63}, 60, {75, 77, 79}

	pitches = su.constrained_walk(
		graph=MELODIC_GRAPH,
		start=start,
		length=16,
		rng=p.rng,
		pins=pins,
		end=end,
		avoid=avoid,
		weight_modifier=modifier,
		before_choice=record_source,
	)
	anchors = {1, 16} | set(pins.keys())
	velocities = [96 if (i + 1) in anchors else 74 for i in range(16)]
	p.sequence(steps=range(16), pitches=pitches, velocities=velocities, durations=0.22)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain gentle minor harmony beneath the constrained melody."""

	p.chord(chord, root=48, count=3, velocity=(48, 60), legato=0.92)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
