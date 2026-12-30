"""Explicit source binding and graph walks share the same scale vocabulary."""

import random
import typing

import pytest

import subsequence
import subsequence.chord_graphs
import subsequence.intervals


def _names (value: subsequence.Progression, key: str = "C") -> typing.List[str]:

	return [span.chord.name() for span in value.resolve(key).spans]


def test_source_follows_tonic_and_preserves_slots () -> None:

	phrase = subsequence.progression([(1, 2), ("IV", 3), (6, 1)])
	colour = phrase.borrow([2, 3], source="dorian")
	assert _names(colour) == ["C", "F", "Adim"]
	assert _names(colour, "D") == ["D", "G", "Bdim"]
	assert _names(phrase.borrow(2))[1] == "Fm"
	assert colour.spans[0] == phrase.spans[0]
	assert [span.beats for span in colour.spans] == [2, 3, 1]
	assert colour.borrow(2, source="dorian") == colour
	assert _names(colour.borrow(2, source="aeolian"))[1] == "Fm"
	assert colour.borrow([2, 3]) == phrase
	assert colour.extend(9).resolve("C").spans[1].extension_intervals == (10, 14)


def test_explicit_source_validation_and_special_degrees (caplog: pytest.LogCaptureFixture) -> None:

	with pytest.raises(ValueError, match="missing_mode"):
		subsequence.progression([1]).borrow(1, source="missing_mode")
	with pytest.raises(ValueError, match="degree 7"):
		subsequence.progression([7]).borrow(1, source="whole_tone").resolve("C")
	with pytest.raises(ValueError, match="concrete"):
		subsequence.progression(["C"]).borrow(1, source="dorian")

	phrase = subsequence.progression(["bVII", "V/V"])
	assert phrase.borrow([1, 2], source="dorian") == phrase
	assert caplog.text.count("cannot be borrowed") == 2


@pytest.mark.parametrize("mode", ["ionian", "dorian", "phrygian", "lydian", "mixolydian", "aeolian", "locrian"])
def test_inferred_stacks_match_modal_tables (mode: str, monkeypatch: pytest.MonkeyPatch) -> None:

	intervals, declared = subsequence.intervals.SCALE_MODE_MAP[mode]
	monkeypatch.setitem(subsequence.intervals.SCALE_MODE_MAP, mode, (intervals, None))
	assert [subsequence.chord_graphs._degree_quality(mode, i) for i in range(1, 8)] == declared


def test_registered_scale_and_override (monkeypatch: pytest.MonkeyPatch) -> None:

	monkeypatch.setattr(subsequence.intervals, "SCALE_MODE_MAP", subsequence.intervals.SCALE_MODE_MAP.copy())
	monkeypatch.setattr(subsequence.intervals, "INTERVAL_DEFINITIONS", subsequence.intervals.INTERVAL_DEFINITIONS.copy())
	steps = [0, 2, 3, 5, 7, 9, 10]
	subsequence.register_scale("custom_source", steps)
	graph = subsequence.ScaleGraph("custom_source")
	phrase = subsequence.progression(["iv"]).borrow(1, source="custom_source")
	assert _names(phrase) == ["F"]
	assert phrase.extend(7).resolve("C").spans[0].label() == "F7"
	with pytest.raises(ValueError, match="no chord qualities"):
		subsequence.progression([4]).resolve("C", "custom_source")

	for qualities, expected in [(None, "G"), (["minor"] * 7, "Gm")]:
		subsequence.register_scale("custom_source", steps, qualities=qualities)
		assert _names(phrase, "D") == [expected]
		assert _names(subsequence.Progression.generate(graph, end=4, seed=2), "D")[-1] == expected
		piece = subsequence.Composition(key="D", seed=2)
		piece.harmony(style=graph)
		assert _names(piece.freeze(5, end=4))[-1] == expected


def test_inference_failures_name_the_degree (monkeypatch: pytest.MonkeyPatch) -> None:

	with pytest.raises(ValueError, match="major_pentatonic.*degree 1"):
		subsequence.ScaleGraph("major_pentatonic").build("C")
	monkeypatch.setitem(subsequence.chords.CHORD_INTERVALS, "duplicate", [0, 4, 8])
	with pytest.raises(ValueError, match="whole_tone.*degree 1"):
		subsequence.progression([1]).borrow(1, source="whole_tone").resolve("C")
	monkeypatch.setitem(subsequence.intervals.SCALE_MODE_MAP, "pair", ("pair", None))
	monkeypatch.setitem(subsequence.intervals.INTERVAL_DEFINITIONS, "pair", [0, 7])
	with pytest.raises(ValueError, match="pair.*degree 1"):
		subsequence.ScaleGraph("pair").build("C")


def test_graph_walk_constraints_and_transposition () -> None:

	graph = subsequence.ScaleGraph("dorian")
	network, tonic = graph.build("D")
	vocabulary = set(network.nodes())
	assert len(vocabulary) == 7
	for node in vocabulary:
		assert {target for target, weight in network.get_transitions(node)} == vocabulary - {node}

	walk = subsequence.Progression.generate(graph, seed=42, bars=32, beats=2, pins={2: 4}, avoid=[3], end=1)
	assert walk == subsequence.Progression.generate(graph, seed=42, bars=32, beats=2, pins={2: 4}, avoid=[3], end=1)
	assert _names(walk, "D")[:2] == ["Dm", "G"]
	assert _names(walk, "D")[-1] == tonic.name()
	assert "F" not in _names(walk, "D")
	assert all(span.beats == 2 and span.chord in vocabulary for span in walk.resolve("D").spans)
	assert _names(walk, "D") == _names(subsequence.Progression.generate(graph, seed=42, key="D", bars=32, beats=2, pins={2: 4}, avoid=[3], end=1))

	rng = random.Random(21)
	before = rng.getstate()
	with pytest.raises(ValueError, match="vocabulary"):
		subsequence.Progression.generate(graph, rng=rng, pins={1: "C"})
	with pytest.raises(ValueError, match="no path"):
		subsequence.Progression.generate(graph, rng=rng, bars=2, end=1)
	assert rng.getstate() == before


def test_cadences_use_only_compatible_chords () -> None:

	graph = subsequence.ScaleGraph("dorian")
	assert _names(subsequence.Progression.generate(graph, seed=3, cadence="soft"))[-2:] == ["F", "Cm"]
	with pytest.raises(ValueError, match="outside scale"):
		subsequence.Progression.generate(graph, seed=3, cadence="strong")
	with pytest.raises(ValueError, match="seven degrees"):
		subsequence.Progression.generate(subsequence.ScaleGraph("whole_tone"), seed=3, cadence="soft")
	piece = subsequence.Composition(key="C", seed=5)
	piece.harmony(style=graph)
	with pytest.raises(ValueError, match="outside scale"):
		piece.request_cadence("strong", bar=4)
	with pytest.raises(ValueError, match="outside scale"):
		piece.section_cadence("verse", "open")
	assert _names(piece.freeze(6, cadence="soft"))[-2:] == ["F", "Cm"]


@pytest.mark.parametrize("mode", ["dorian", "whole_tone"])
def test_live_graph_pins_and_timing (mode: str) -> None:

	def capture () -> subsequence.Progression:

		piece = subsequence.Composition(key="D", seed=8)
		piece.harmony(style=subsequence.ScaleGraph(mode), cycle_beats=2)
		piece.pin_chord(3, 4)
		assert piece._resolve_pin(3).name() == ("G" if mode == "dorian" else "G#+")
		return piece.freeze(16, end=4, avoid=[2])

	value = capture()
	assert value == capture()
	assert all(span.beats == 2 for span in value.spans)
	assert len(set(_names(value))) >= 4


def test_existing_seeded_walk () -> None:

	assert _names(subsequence.Progression.generate(seed=13)) == ["C", "F", "Dm", "G", "Am", "Dm", "G", "C"]
