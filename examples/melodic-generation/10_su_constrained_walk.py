"""Didactic example 10 - su.constrained_walk graph-based melodic sequences.

Focuses exclusively on ``subsequence.sequence_utils.constrained_walk()`` over
a melodic ``WeightedGraph[int]``, covering every parameter, backward
feasibility validation, and soft-modifier stall fallback:

- ``graph``: Directed ``WeightedGraph`` of allowed melodic transitions and
  positive integer weights (steps, thirds, and labelled anchor leaps).
- ``start`` and ``length``: Fixed pitch at 1-based position ``1`` over a
  16-position sixteenth-note bar (position ``k`` maps to 0-based step ``k - 1``
  at beat offset ``(k - 1) * 0.25``, so position ``5`` is step ``4`` / beat
  ``1.0``, position ``9`` is step ``8`` / beat ``2.0``, position ``13`` is step
  ``12`` / beat ``3.0``, and position ``16`` is step ``15`` / beat ``3.75``).
- ``rng``: Random stream consumed **only** during the forward walk.
- ``pins``, ``end``, and ``avoid``:
  - ``pins``: ``{position: pitch}`` 1-based structural anchors.
  - ``end``: Required final pitch at position ``length`` (sugar for ``pins[length]``).
  - ``avoid``: Nodes excluded from chosen positions ``2..length`` (position ``1``
    ``start`` is exempt).
  - **Unsatisfiable constraints**: A backward boolean feasibility pass checks
    reachability of every pin before drawing from ``rng``, raising ``ValueError``
    immediately without advancing the RNG state if no valid path exists.
- ``weight_modifier`` and **stall fallback**:
  - ``fn(source, target, weight) -> float`` scales feasible edge weights using
    live history (recorded via ``before_choice`` and ``after_choice``).
  - If ``weight_modifier`` returns ``<= 0.0`` for **every** feasible candidate at
    some step, stall detection falls back to the graph's unmodified edge weights
    among the feasible targets so hard constraints still win ("satisfaction beats
    character").

Renders 16 bars to ``10_su_constrained_walk.mid``.
"""

import pathlib
import random
import typing

import subsequence
import subsequence.sequence_utils as su
import subsequence.weighted_graph as wg

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_WALK_CHANNEL = 1

composition = subsequence.Composition(bpm=116, key="C", scale="minor", seed=88)

# C minor pitches across one-and-a-half octaves (C4 to G5).
SCALE_PITCHES = [60, 62, 63, 65, 67, 68, 70, 72, 74, 75, 77, 79]


def build_melodic_graph (pitches: typing.Sequence[int]) -> wg.WeightedGraph[int]:

	"""Construct a weighted directed pitch-transition graph with edge labels."""

	graph: wg.WeightedGraph[int] = wg.WeightedGraph()

	for idx, src in enumerate(pitches):
		# High weight for adjacent scale steps (+/- 1 degree).
		for step_offset in (-1, 1):
			neighbour = idx + step_offset
			if 0 <= neighbour < len(pitches):
				graph.add_transition(src, pitches[neighbour], weight=8, label="step")

		# Medium weight for diatonic thirds (+/- 2 degrees).
		for skip_offset in (-2, 2):
			skip_idx = idx + skip_offset
			if 0 <= skip_idx < len(pitches):
				graph.add_transition(src, pitches[skip_idx], weight=3, label="third")

		# Structural leaps between tonic/fifth anchors (60, 67, 72).
		for anchor in (60, 67, 72):
			if anchor != src and anchor in pitches:
				graph.add_transition(src, anchor, weight=2, label="anchor")

	return graph


MELODIC_GRAPH = build_melodic_graph(SCALE_PITCHES)


def verify_backward_feasibility_guard () -> None:

	"""Demonstrate that impossible pins raise ValueError before touching rng."""

	guard_rng = random.Random(999)
	state_before = guard_rng.getstate()

	# Position 2 (step 1, beat 0.25) cannot reach G5 (79) in one transition from C4 (60).
	try:
		su.constrained_walk(
			graph=MELODIC_GRAPH,
			start=60,
			length=16,
			rng=guard_rng,
			pins={2: 79},
		)
	except ValueError:
		pass
	else:
		raise AssertionError("Expected ValueError for unreachable pin at position 2")

	# Backward feasibility failed upfront, so zero draws were consumed from guard_rng.
	assert guard_rng.getstate() == state_before


verify_backward_feasibility_guard()


@composition.pattern(channel=LEAD_WALK_CHANNEL, beats=4)
def constrained_graph_melody (p: subsequence.PatternBuilder) -> None:

	"""Generate a 16-note bar satisfying structural pins, destination, avoid, and fallback."""

	recent_sources: typing.List[int] = []
	chosen_log: typing.List[int] = []

	def record_source (source: int) -> None:

		"""Track source nodes before each draw so weight_modifier sees live history."""

		recent_sources.append(source)
		if len(recent_sources) > 4:
			recent_sources.pop(0)

	def record_chosen (chosen: int) -> None:

		"""Record each selected target node during the forward walk."""

		chosen_log.append(chosen)

	def melodic_modifier (source: int, target: int, weight: int) -> float:

		"""Penalise recently visited pitches and favour stepwise reversal after skips."""

		_ = weight
		multiplier = 1.0

		visits = sum(1 for h in recent_sources if h == target)
		if visits > 0:
			multiplier *= 0.35 ** visits

		if len(recent_sources) >= 2:
			prev_move = source - recent_sources[-2]
			next_move = target - source
			if abs(prev_move) > 3 and prev_move * next_move < 0:
				if MELODIC_GRAPH.get_label(source, target) == "step":
					multiplier *= 2.5

		return multiplier

	def stalling_modifier (source: int, target: int, weight: int) -> float:

		"""Suppress all pitches below 75; with >= 75 in avoid, triggers stall fallback."""

		_ = (source, weight)
		return 1.0 if target >= 75 else 0.0

	phase = p.cycle % 4

	if phase == 0:
		# Opening bar: start on C4 (pos 1 / step 0 / beat 0.0), pin Eb4 at pos 5
		# (step 4 / beat 1.0), G4 at pos 9 (step 8 / beat 2.0), Ab4 at pos 13
		# (step 12 / beat 3.0), close on G4 (pos 16 / step 15 / beat 3.75), avoid > C5.
		start_pitch = 60
		bar_pins = {5: 63, 9: 67, 13: 68}
		bar_end = 67
		bar_avoid = {74, 75, 77, 79}
		active_modifier = melodic_modifier

	elif phase == 1:
		# Answering bar: pin G4 at beat 1.0 (pos 5), C5 at beat 2.0 (pos 9),
		# F4 at beat 3.0 (pos 13), avoid Ab4 (68) and upper apex, close on C4 (60).
		start_pitch = 60
		bar_pins = {5: 67, 9: 72, 13: 65}
		bar_end = 60
		bar_avoid = {68, 77, 79}
		active_modifier = melodic_modifier

	elif phase == 2:
		# Climax bar: empty avoid unlocks upper register; pin Bb4 at beat 1.0 (pos 5)
		# and G5 (79) apex at beat 2.5 (pos 11 / step 10), close on C5 (72).
		start_pitch = 60
		bar_pins = {5: 70, 11: 79}
		bar_end = 72
		bar_avoid = set()
		active_modifier = melodic_modifier

	else:
		# Resolution + modifier stall-fallback bar: start on G5 (79) at pos 1 (start is
		# exempt from avoid!), forbid >= 75 on positions 2..16 via avoid={75, 77, 79},
		# and pass stalling_modifier (which returns 0.0 for all targets < 75). Every
		# step stalls to total <= 0 and cleanly falls back to unmodified feasible weights.
		start_pitch = 79
		bar_pins = {5: 72, 9: 67, 13: 63}
		bar_end = 60
		bar_avoid = {75, 77, 79}
		active_modifier = stalling_modifier

	pitches = su.constrained_walk(
		graph=MELODIC_GRAPH,
		start=start_pitch,
		length=16,
		rng=p.rng,
		pins=bar_pins,
		end=bar_end,
		avoid=bar_avoid,
		weight_modifier=active_modifier,
		before_choice=record_source,
		after_choice=record_chosen,
	)

	assert pitches[0] == start_pitch and pitches[-1] == bar_end
	assert len(chosen_log) == 15
	assert all(p not in bar_avoid for p in pitches[1:])

	structural_positions = {1, 16} | set(bar_pins.keys())
	velocities = [98 if (i + 1) in structural_positions else 76 for i in range(16)]

	p.sequence(steps=range(16), pitches=pitches, velocities=velocities, durations=0.22)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
