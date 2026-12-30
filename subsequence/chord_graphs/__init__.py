"""
Chord graph builders for different harmonic transition models.
"""

import abc
import typing

import subsequence.chords
import subsequence.intervals
import subsequence.weighted_graph


# Shared transition weights used by all chord graph builders.
WEIGHT_STRONG = 6
WEIGHT_MEDIUM = 4
WEIGHT_COMMON = 3
WEIGHT_DECEPTIVE = 2
WEIGHT_WEAK = 1


class ChordGraph (abc.ABC):

	"""Abstract base for chord transition graphs."""

	@abc.abstractmethod
	def build (self, key_name: str) -> typing.Tuple[subsequence.weighted_graph.WeightedGraph[subsequence.chords.Chord], subsequence.chords.Chord]:

		"""Build the weighted graph and return it with the tonic chord."""

		...

	@abc.abstractmethod
	def gravity_sets (self, key_name: str) -> typing.Tuple[typing.Set[subsequence.chords.Chord], typing.Set[subsequence.chords.Chord]]:

		"""Return (diatonic_set, functional_set) for key gravity weighting."""

		...


def validate_key_name (key_name: str) -> int:

	"""Validate a key name and return its pitch class.

	Raises ValueError if the key name is not recognised.

	Parameters:
		key_name: Note name (e.g., ``"C"``, ``"F#"``, ``"Bb"``)

	Returns:
		Pitch class integer (0-11)
	"""

	return subsequence.chords.key_name_to_pc(key_name)


def build_diatonic_chords (scale_pcs: typing.List[int], degree_qualities: typing.List[str]) -> typing.List[subsequence.chords.Chord]:

	"""Build chords for each scale degree.

	Parameters:
		scale_pcs: Pitch class for each degree (e.g., from ``scale_pitch_classes(key_pc, mode)``)
		degree_qualities: Chord quality for each degree (e.g., ``["major", "minor", ...]``)

	Returns:
		List of Chord objects, one per scale degree
	"""

	chords: typing.List[subsequence.chords.Chord] = []

	for root_pc, quality in zip(scale_pcs, degree_qualities):
		chords.append(subsequence.chords.Chord(root_pc=root_pc, quality=quality))

	return chords


def _major_key_gravity_sets (key_name: str) -> typing.Tuple[typing.Set[subsequence.chords.Chord], typing.Set[subsequence.chords.Chord]]:

	"""Return diatonic and functional chord sets for a major key."""

	key_pc = validate_key_name(key_name)
	scale_pcs = subsequence.intervals.scale_pitch_classes(key_pc, "ionian")

	chords = build_diatonic_chords(scale_pcs, subsequence.intervals.IONIAN_QUALITIES)
	diatonic: typing.Set[subsequence.chords.Chord] = set(chords)

	# Functional set: I, ii, V, V7.
	function_intervals = [0, 2, 7]
	function_qualities = ["major", "minor", "major"]

	function_chords: typing.Set[subsequence.chords.Chord] = set()

	for interval, quality in zip(function_intervals, function_qualities):
		root_pc = (key_pc + interval) % 12
		function_chords.add(subsequence.chords.Chord(root_pc=root_pc, quality=quality))

	dominant_7th = subsequence.chords.Chord(root_pc=(key_pc + 7) % 12, quality="dominant_7th")
	function_chords.add(dominant_7th)
	diatonic.add(dominant_7th)

	return diatonic, function_chords

def _degree_quality (scale: str, degree: int) -> str:

	"""Read a declared quality or recognise one root-relative stack of thirds."""

	pcs = subsequence.intervals.scale_pitch_classes(0, scale)
	_, qualities = subsequence.intervals.SCALE_MODE_MAP[scale]
	if not 1 <= degree <= len(pcs):
		raise ValueError(f"Scale {scale!r} has no degree {degree}")

	if qualities is not None:
		quality = qualities[degree - 1]
		if quality not in subsequence.chords.CHORD_INTERVALS:
			raise ValueError(f"Scale {scale!r} degree {degree} declares unknown quality {quality!r}")
		return quality

	stack = subsequence.intervals.get_diatonic_intervals(pcs)[degree - 1]
	shape = sorted((pitch - stack[0]) % 12 for pitch in stack)
	matches = [
		name for name, tones in subsequence.chords.CHORD_INTERVALS.items()
		if sorted(tone % 12 for tone in tones) == shape
	]

	if len(set(shape)) != 3 or len(matches) != 1:
		raise ValueError(f"Scale {scale!r} degree {degree} requires a unique triad for {shape}, found {matches}")

	return matches[0]


class ScaleGraph (ChordGraph):

	"""Build a chord graph from a named or registered scale.

	Declared qualities take priority. Otherwise each degree stacks every
	other scale note twice, wrapping at the octave. Three distinct pitches
	must match exactly one registered chord shape relative to the root.
	Every distinct pair connects, with weight 4 for adjacent degrees
	(including wraparound) and 2 for other moves. The tonic starts the walk
	and receives the key pull. Cadences require seven degrees and every
	formula chord must belong to the graph.

	Example::

		import subsequence

		graph = subsequence.ScaleGraph("dorian")
		sequence = subsequence.Progression.generate(style=graph, seed=12)
		print(sequence.resolve("D").describe())
		piece = subsequence.Composition(key="D", seed=12)
		piece.harmony(style=graph, cycle_beats=2)
		print(piece.freeze(8).describe())
	"""

	def __init__ (self, scale: str) -> None:

		"""Select the scale whose degrees supply the graph."""

		self.scale = scale

	def _chords (self, key_name: str) -> typing.List[subsequence.chords.Chord]:

		"""Resolve every degree before constructing transitions."""

		pcs = subsequence.intervals.scale_pitch_classes(validate_key_name(key_name), self.scale)
		if len(pcs) < 2:
			raise ValueError(f"Scale {self.scale!r} needs at least two degrees for a walk")

		return [subsequence.chords.Chord(pc, _degree_quality(self.scale, degree)) for degree, pc in enumerate(pcs, 1)]

	def build (self, key_name: str) -> typing.Tuple[subsequence.weighted_graph.WeightedGraph[subsequence.chords.Chord], subsequence.chords.Chord]:

		"""Connect each degree to every other degree and start on the tonic."""

		chords = self._chords(key_name)
		graph: subsequence.weighted_graph.WeightedGraph[subsequence.chords.Chord] = subsequence.weighted_graph.WeightedGraph()

		for i, source in enumerate(chords):
			for j, target in enumerate(chords):
				if i != j:
					adjacent = abs(i - j) in (1, len(chords) - 1)
					graph.add_transition(source, target, WEIGHT_MEDIUM if adjacent else WEIGHT_DECEPTIVE)

		return graph, chords[0]

	def gravity_sets (self, key_name: str) -> typing.Tuple[typing.Set[subsequence.chords.Chord], typing.Set[subsequence.chords.Chord]]:

		"""Apply optional functional pull only to the tonic."""

		chords = self._chords(key_name)
		return set(chords), {chords[0]}
