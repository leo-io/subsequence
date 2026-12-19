"""A seeded piece makes the same musical decisions at any resolution, and 24 PPQN plays exactly as it did.

``tests/data/resolution_golden_24ppqn.json`` is the shared piece
(``resolution_piece.py``) rendered on the commit before configurable
resolution, every recorded event with its pulse.  ``ppqn=24`` must reproduce
it event for event: existing seeded pieces keep playing bit for bit.

At other resolutions, the pitches, velocities, controller and bend values a
part sends are the same; only where they land moves, by less than a
twenty-fourth of a beat.  One transform is the exception, and this pins it as
known: ``randomize(timing=...)`` draws once per pulse that holds notes, so two
notes that share a pulse at one resolution and not at another change how many
draws it takes, and the part's random choices after that differ.  That is
how it has always counted, and keeping it is what keeps 24 PPQN bit for bit.
"""

import json
import os
import pathlib
import sys
import typing

import pytest

sys.path.insert(0, os.path.dirname(__file__))

import resolution_piece  # noqa: E402


GOLDEN = pathlib.Path(__file__).parent / "data" / "resolution_golden_24ppqn.json"


def _render (tmp_path: pathlib.Path, bars: int, **kwargs: typing.Any) -> typing.List[typing.Tuple[float, str, int]]:

	composition = resolution_piece.build(**kwargs)
	composition.render(bars=bars, filename=str(tmp_path / "piece.mid"))

	return resolution_piece.recorded(composition)


def test_24_ppqn_plays_exactly_as_it_did_before_resolution_was_configurable (patch_midi: None, tmp_path: pathlib.Path) -> None:

	"""Every event of the golden render, at its pulse, in its order."""

	golden = json.loads(GOLDEN.read_text())
	events = _render(tmp_path, golden["bars"], ppqn=24)

	assert [list(event) for event in events] == golden["events"]


def test_a_piece_at_960_plays_the_same_twice (patch_midi: None, tmp_path: pathlib.Path) -> None:

	"""Same seed, same resolution, same render: nothing in the new clock is left to chance."""

	assert _render(tmp_path, 4) == _render(tmp_path, 4)


def _messages (events: typing.List[typing.Tuple[float, str, int]], channel: int) -> typing.List[str]:

	return sorted(text for _, text, _ in events if f"channel={channel} " in text)


@pytest.mark.parametrize("ppqn", [48, 96, 480, 960, 1920])
def test_the_bass_and_keys_send_the_same_messages_at_every_resolution (patch_midi: None, tmp_path: pathlib.Path, ppqn: int) -> None:

	"""Harmony, pitch, velocity, groove, the controller sweep and the bend all decide the same; only the timing is finer."""

	legacy = _render(tmp_path, 6, ppqn=24)
	fine = _render(tmp_path, 6, ppqn=ppqn)

	for channel in (1, 2):
		assert _messages(fine, channel) == _messages(legacy, channel)


def test_a_part_that_randomises_timing_is_the_same_wherever_no_notes_share_a_pulse (patch_midi: None, tmp_path: pathlib.Path) -> None:

	"""960 and 1920 separate every note the drums place, so they draw alike and the drums match too.

	96 does not: a ratchet's last hit and a swung hat share a pulse there, so
	randomize() makes one draw fewer (see the module docstring).
	"""

	fine = _render(tmp_path, 6, ppqn=960)
	finer = _render(tmp_path, 6, ppqn=1920)

	assert _messages(fine, 9) == _messages(finer, 9)

	# The same moments, each humanised offset rounded to its own resolution.
	doubled = [pulse * 2 for pulse, text, _ in fine if "channel=9 " in text]
	finest = [pulse for pulse, text, _ in finer if "channel=9 " in text]

	assert len(doubled) == len(finest)
	assert max(abs(a - b) for a, b in zip(sorted(doubled), sorted(finest))) <= 2
