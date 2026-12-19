"""Every beat-to-pulse conversion in the package names the resolution it converts at.

The resolution used to be fixed at 24 pulses to the beat, so a conversion that
left the rate to its default was right by construction.  Now each composition
has its own (``ppqn=``, 960 by default), and a conversion that falls back to a
default puts a note at 24 PPQN inside a 960 PPQN pattern: a beat early by a
factor of forty.  These guards walk the package source so that a conversion
added later cannot leave the rate out, and so that nothing reads the legacy
``MIDI_QUARTER_NOTE`` constant as if it were the running resolution.
"""

import ast
import pathlib
import typing

import subsequence


PACKAGE = pathlib.Path(subsequence.__file__).parent

# Each conversion, and how many arguments it takes when the rate is given.
CONVERSIONS: typing.Dict[str, int] = {
	"beats_to_pulses": 2,
	"pulses_per_bar": 2,
	"pulses_per_unit": 2,
	"spaced_onsets": 4,
	"apply_groove": 3,
}

# Where the legacy constants live, and the one module that names them as such.
CONSTANT_HOMES = {"constants/__init__.py", "constants/pulses.py", "timebase.py"}

# Methods of a Timebase, which carries its own rate.
TIMEBASE_RECEIVERS = {"timebase", "_timebase"}


def _called_name (node: ast.Call) -> typing.Optional[str]:

	"""The bare name a call is made by: ``f`` in ``f(x)`` and in ``a.b.f(x)``."""

	if isinstance(node.func, ast.Name):
		return node.func.id

	if isinstance(node.func, ast.Attribute):
		return node.func.attr

	return None


def _receiver (node: ast.Call) -> typing.Optional[str]:

	"""The name a method is called on: ``timebase`` in ``self.timebase.beats_to_pulses(x)``."""

	if isinstance(node.func, ast.Attribute):
		value = node.func.value
		if isinstance(value, ast.Attribute):
			return value.attr
		if isinstance(value, ast.Name):
			return value.id

	return None


def _conversions_without_a_rate (source: str) -> typing.List[typing.Tuple[int, str]]:

	"""Line and name of each conversion call that leaves its resolution to the default."""

	found = []

	for node in ast.walk(ast.parse(source)):

		if not isinstance(node, ast.Call):
			continue

		name = _called_name(node)

		if name not in CONVERSIONS or _receiver(node) in TIMEBASE_RECEIVERS:
			continue

		keywords = {keyword.arg for keyword in node.keywords}
		rate_given = len(node.args) >= CONVERSIONS[name] or keywords & {"pulses_per_beat", "pulses_per_quarter"}

		if not rate_given:
			found.append((node.lineno, name))

	return found


def _legacy_constant_reads (source: str) -> typing.List[int]:

	"""Lines that read ``MIDI_QUARTER_NOTE`` or one of its siblings."""

	names = {"MIDI_QUARTER_NOTE", "MIDI_SIXTEENTH_NOTE", "MIDI_EIGHTH_NOTE", "MIDI_HALF_NOTE", "MIDI_WHOLE_NOTE", "MIDI_THIRTYSECOND_NOTE"}

	return [
		node.lineno for node in ast.walk(ast.parse(source))
		if (isinstance(node, ast.Attribute) and node.attr in names) or (isinstance(node, ast.Name) and node.id in names)
	]


def _package_sources () -> typing.Iterator[typing.Tuple[str, str]]:

	"""Each module's path inside the package, and its source."""

	for path in sorted(PACKAGE.rglob("*.py")):
		yield str(path.relative_to(PACKAGE)), path.read_text()


def test_no_conversion_leaves_its_resolution_to_the_default () -> None:

	"""beats_to_pulses, the metre's pulse counts, spaced_onsets and apply_groove all name their rate."""

	offenders = {
		name: lines
		for name, source in _package_sources()
		if name not in CONSTANT_HOMES and (lines := _conversions_without_a_rate(source))
	}

	assert not offenders, f"pass the pattern's or the sequencer's resolution: {offenders}"


def test_nothing_reads_the_legacy_pulse_constants_as_the_resolution () -> None:

	"""``MIDI_QUARTER_NOTE`` is 24 for ever; the running rate comes from the composition."""

	offenders = {
		name: lines
		for name, source in _package_sources()
		if name not in CONSTANT_HOMES and (lines := _legacy_constant_reads(source))
	}

	assert not offenders, f"read the resolution from the pattern or sequencer, not a constant: {offenders}"


def test_the_guards_recognise_what_they_forbid () -> None:

	"""Each spelling is caught, and a call that names its rate passes."""

	assert _conversions_without_a_rate("x = subsequence.constants.pulses.beats_to_pulses(beat)") == [(1, "beats_to_pulses")]
	assert _conversions_without_a_rate("x = metre.pulses_per_bar(ts)") == [(1, "pulses_per_bar")]
	assert _conversions_without_a_rate("x = spaced_onsets(0.0, end, spacing)") == [(1, "spaced_onsets")]
	assert _conversions_without_a_rate("x = apply_groove(steps, groove, strength=1.0)") == [(1, "apply_groove")]
	assert _conversions_without_a_rate("x = beats_to_pulses(beat, ppqn)") == []
	assert _conversions_without_a_rate("x = beats_to_pulses(beat, pulses_per_beat=ppqn)") == []
	assert _conversions_without_a_rate("x = self.timebase.beats_to_pulses(beat)") == []
	assert _legacy_constant_reads("x = subsequence.constants.MIDI_QUARTER_NOTE") == [1]
	assert _legacy_constant_reads("x = self.pulses_per_beat") == []
