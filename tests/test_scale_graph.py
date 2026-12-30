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
	assert [subsequence.intervals._degree_quality(mode, i) for i in range(1, 8)] == declared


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


@pytest.mark.parametrize("extension", [7, 9, 11, 13])
def test_nonheptatonic_extensions (extension: int) -> None:

	with pytest.raises(ValueError, match="seven degrees.*whole_tone"):
		subsequence.progression([1]).borrow(1, source="whole_tone").extend(extension).resolve("C")
	with pytest.raises(ValueError, match="seven degrees.*whole_tone"):
		subsequence.Progression.generate(subsequence.ScaleGraph("whole_tone"), seed=1).extend(extension).resolve("C")


def test_source_sevenths_and_generated_context () -> None:

	written = subsequence.progression(["IV7"]).borrow(1, source="dorian")
	assert written.borrow(1) == subsequence.progression(["IV7"])
	graph = subsequence.ScaleGraph("dorian")
	piece = subsequence.Composition(key="D", seed=1)
	piece.harmony(style=graph)
	for phrase in (
		written,
		subsequence.progression([4]).borrow(1, source="dorian").extend(7),
		subsequence.Progression.generate(graph, end=4, seed=1).extend(7),
		subsequence.Progression.generate(graph, key="D", end=4, seed=1).extend(7),
		piece.freeze(4, end=4).extend(7),
	):
		span = phrase.resolve("D").spans[-1]
		assert span.label() == "G7"
		assert span.decorated_intervals() == [0, 4, 7, 10]


def test_altered_dominant_root (monkeypatch: pytest.MonkeyPatch) -> None:

	monkeypatch.setattr(subsequence.intervals, "SCALE_MODE_MAP", subsequence.intervals.SCALE_MODE_MAP.copy())
	monkeypatch.setattr(subsequence.intervals, "INTERVAL_DEFINITIONS", subsequence.intervals.INTERVAL_DEFINITIONS.copy())
	subsequence.register_scale("flat_five", [0, 2, 4, 5, 6, 9, 11], qualities=["major"] * 7)
	graph = subsequence.ScaleGraph("flat_five")
	with pytest.raises(ValueError, match="incompatible degree V"):
		subsequence.Progression.generate(graph, seed=1, cadence="strong")
	piece = subsequence.Composition(key="D")
	piece.harmony(style=graph)
	with pytest.raises(ValueError, match="incompatible degree V"):
		piece.request_cadence("strong", bar=4)


@pytest.mark.parametrize("mode", ["dorian", "locrian", "harmonic_minor", "whole_tone"])
def test_root_gravity_and_pitch_repetition (mode: str) -> None:

	counts = []
	for pull in (0.0, 1.0):
		walk = subsequence.Progression.generate(subsequence.ScaleGraph(mode), key="C", bars=512, seed=4, key_pull=pull)
		roots = [span.chord.root_pc for span in walk.spans]
		assert all(a != b for a, b in zip(roots, roots[1:]))
		counts.append(roots.count(0))
		sets = [{(span.chord.root_pc + n) % 12 for n in span.decorated_intervals()} for span in walk.spans]
		repeats = sum(a == b for a, b in zip(sets, sets[1:]))
		if mode == "whole_tone":
			assert len(set(map(frozenset, sets))) == 2
			assert 0 < repeats < len(sets) // 2
		else:
			assert repeats == 0
	assert counts[1] > counts[0]


def test_scale_clock (tmp_path: typing.Any) -> None:

	piece = subsequence.Composition(key="D", seed=1)
	piece.harmony(style=subsequence.ScaleGraph("dorian"), cycle_beats=4)
	piece.pin_chord(2, 4)
	heard = []

	@piece.pattern(channel=1, beats=4)
	def capture (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

		heard.append(chord.name())
		p.note(60, beat=0)

	piece.render(bars=4, filename=str(tmp_path / "clock.mid"))
	assert heard[:2] == ["Dm", "G"]
	assert len(heard) >= 4


@pytest.mark.parametrize("style, expected", [
	("functional_major", "C F Dm G Am Dm G C"),
	("diatonic_major", "C F Dm G Am Dm G C"),
	("aeolian_minor", "Cm Fm G# G G# A# Cm Fm"),
	("lydian_major", "C D G Am C D C D"),
	("dorian_minor", "Cm F Gm F Adim Gm Cm F"),
	("hooktheory_major", "C G F Dm Bdim C G C"),
	("pop_major", "C G F Dm Bdim C G C"),
	("phrygian_minor", "Cm C#m Cm Fm Gm Cm C#m Cm"),
	("chromatic_mediant", "C D# A E A C D# C"),
	("suspended", "Csus2 Fsus2 A#sus2 Csus2 A#sus2 Csus2 Fsus2 Fsus4"),
	("mixolydian", "C A# F A# F C A# C"),
	("whole_tone", "C+ E+ G#+ A#+ G#+ C+ D+ C+"),
	("diminished", "Cdim D#dim Adim F#dim G7 C#7 Cdim D#dim"),
	("turnaround", "C Am D7 G C Am Dm G7"),
	("turnaround_global", "C Am D7 G C Am Dm G7"),
])
def test_predefined_styles (style: str, expected: str) -> None:

	assert _names(subsequence.Progression.generate(style, seed=13)) == expected.split()


@pytest.mark.parametrize("roman", ["IV", "IV7"])
def test_borrowed_extensions_survive_resolution (roman: str) -> None:

	phrase = subsequence.progression([roman]).borrow(1, source="dorian")
	for value in (
		phrase.extend(9).resolve("C"),
		phrase.resolve("C").extend(9),
		phrase.extend(7).resolve("C").extend(9),
	):
		assert value.spans[0].label() == "F9"
		assert value.spans[0].decorated_intervals() == [0, 4, 7, 10, 14]


def test_declared_seventh_takes_priority (monkeypatch: pytest.MonkeyPatch) -> None:

	monkeypatch.setattr(subsequence.intervals, "SCALE_MODE_MAP", subsequence.intervals.SCALE_MODE_MAP.copy())
	monkeypatch.setattr(subsequence.intervals, "INTERVAL_DEFINITIONS", subsequence.intervals.INTERVAL_DEFINITIONS.copy())
	mode = "dominant_override"
	subsequence.register_scale(mode, [0, 2, 4, 5, 7, 9, 11], qualities=["dominant_7th"] * 7)
	for phrase in (
		subsequence.progression([1]).borrow(1, source=mode),
		subsequence.Progression.generate(subsequence.ScaleGraph(mode), seed=4),
	):
		span = phrase.extend(9).resolve("C").spans[0]
		assert span.label() == "C9"
		assert span.decorated_intervals() == [0, 4, 7, 10, 14]


def test_scale_snapshot_survives_registration (monkeypatch: pytest.MonkeyPatch) -> None:

	monkeypatch.setattr(subsequence.intervals, "SCALE_MODE_MAP", subsequence.intervals.SCALE_MODE_MAP.copy())
	monkeypatch.setattr(subsequence.intervals, "INTERVAL_DEFINITIONS", subsequence.intervals.INTERVAL_DEFINITIONS.copy())
	mode = "replaceable"
	subsequence.register_scale(mode, [0, 2, 3, 5, 7, 9, 10])
	graph = subsequence.ScaleGraph(mode)
	piece = subsequence.Composition(key="D", seed=4)
	piece.harmony(style=graph)
	phrases = (
		subsequence.Progression.generate(graph, seed=4, pins={2: 7}, end=4),
		subsequence.Progression.generate(graph, seed=4, key="D", end=4),
		piece.freeze(8, end=4),
		subsequence.progression([4]).borrow(1, source=mode).resolve("D"),
	)
	before = [phrase.extend(9).resolve("D") for phrase in phrases]
	subsequence.register_scale(mode, [0, 2, 4, 5, 7, 9, 11])
	for phrase, expected in zip(phrases, before):
		actual = phrase.extend(9).resolve("D")
		assert actual == expected
		assert actual.spans[-1].label() == "G9"


def test_active_graph_keeps_registered_degrees (monkeypatch: pytest.MonkeyPatch) -> None:

	monkeypatch.setattr(subsequence.intervals, "SCALE_MODE_MAP", subsequence.intervals.SCALE_MODE_MAP.copy())
	monkeypatch.setattr(subsequence.intervals, "INTERVAL_DEFINITIONS", subsequence.intervals.INTERVAL_DEFINITIONS.copy())
	mode = "live_replaceable"
	subsequence.register_scale(mode, [0, 2, 3, 5, 7, 9, 10])
	graph = subsequence.ScaleGraph(mode)
	piece = subsequence.Composition(key="D", seed=4)
	piece.harmony(style=graph)
	subsequence.register_scale(mode, [0, 2, 4, 5, 7, 9, 11])
	piece.pin_chord(3, 3)
	assert piece._resolve_pin(3).name() == "F"
	phrase = piece.freeze(8, pins={2: 3}, cadence="soft").extend(7)
	assert phrase.spans[1].label() == "Fmaj7"
	assert phrase.spans[-2].label() == "G7"
	assert phrase.spans[-1].label() == "Dm7"
	fresh = subsequence.Composition(key="D", seed=4)
	fresh.harmony(style=graph)
	assert fresh.freeze(1).spans[0].label() == "D"


def test_sixth_does_not_replace_scale_seventh (monkeypatch: pytest.MonkeyPatch) -> None:

	monkeypatch.setattr(subsequence.intervals, "SCALE_MODE_MAP", subsequence.intervals.SCALE_MODE_MAP.copy())
	monkeypatch.setattr(subsequence.intervals, "INTERVAL_DEFINITIONS", subsequence.intervals.INTERVAL_DEFINITIONS.copy())
	monkeypatch.setattr(subsequence.chords, "CHORD_INTERVALS", subsequence.chords.CHORD_INTERVALS.copy())
	subsequence.register_chord_quality("audit_min6", [0, 3, 7, 9])
	mode = "sixth_override"
	subsequence.register_scale(mode, [0, 2, 3, 5, 7, 9, 10], qualities=["audit_min6", "diminished_7th"] + ["major"] * 5)
	for phrase in (
		subsequence.progression([1, 2]).borrow([1, 2], source=mode),
		subsequence.Progression.generate(subsequence.ScaleGraph(mode), bars=2, end=2, seed=4),
	):
		sevenths = phrase.extend(7).resolve("C").spans
		assert sevenths[0].decorated_intervals() == [0, 3, 7, 9, 10]
		assert sevenths[1].decorated_intervals() == [0, 3, 6, 9]
		assert phrase.extend(9).resolve("C").spans[0].decorated_intervals() == [0, 3, 7, 9, 10, 14]
