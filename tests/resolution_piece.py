"""A seeded piece that leans on everything resolution touches, shared by the resolution tests.

It swings, grooves, humanises, ratchets, strums, ramps a controller and a
pitch bend, and ramps the tempo, so a render of it moves through every path
where the internal resolution decides where something lands.  Kept apart
from the tests so the golden capture of its 24 PPQN render
(``tests/data/resolution_golden_24ppqn.json``) and the tests that compare
against it build exactly the same piece.
"""

import typing

import mido

import subsequence
import subsequence.constants.instruments.gm_drums as gm_drums
import subsequence.groove


def build (**composition_kwargs: typing.Any) -> "subsequence.Composition":

	"""The piece, with *composition_kwargs* passed to ``Composition`` (``ppqn=`` and the like)."""

	composition = subsequence.Composition(bpm=118, key="D", seed=7, **composition_kwargs)
	composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)

	@composition.pattern(channel=10, beats=4, drum_note_map=gm_drums.GM_DRUM_MAP)
	def drums (p: typing.Any) -> None:

		p.hit_steps("kick_1", [0, 4, 8, 11, 12], velocity=100)
		p.hit_steps("snare_1", [4, 12], velocity=(90, 110))
		p.hit_steps("hi_hat_closed", range(16), velocity=(50, 90), probability=0.8)
		p.ratchet(subdivisions=3, steps=[15])
		p.swing(58)
		p.randomize(timing=0.03, velocity=0.1)

	@composition.pattern(channel=2, beats=3)
	def bass (p: typing.Any, chord: typing.Any) -> None:

		root = chord.root_note(38)
		p.sequence(steps=[0, 3, 6, 9], pitches=[root, root + 7, root + 12, root], grid=12)
		p.groove(subsequence.groove.Groove(grid=0.25, offsets=[0.0, 0.013, -0.007, 0.021]))
		p.legato(0.85)
		p.cc_ramp(74, 20, 110, beat_start=0.0, beat_end=3.0)

	@composition.pattern(channel=3, beats=4)
	def keys (p: typing.Any, chord: typing.Any) -> None:

		p.strum(chord, root=60, spacing=0.037, beat=0.0)
		p.arpeggio(chord.tones(root=72, count=5), spacing=1 / 3, velocity=(70, 95))
		p.pitch_bend_ramp(0.0, 0.3, beat_start=2.0, beat_end=3.5)

	composition.target_bpm(132, bars=2, shape="ease_in_out")

	return composition


def recorded (composition: "subsequence.Composition") -> typing.List[typing.Tuple[float, str, int]]:

	"""The render's recorded events as plain data: pulse, the message as text, and device."""

	events = composition._sequencer.recorded_events

	return [(float(pulse), str(_without_time(message)), device) for pulse, message, device in events]


def _without_time (message: typing.Union[mido.Message, mido.MetaMessage]) -> typing.Union[mido.Message, mido.MetaMessage]:

	"""The message with its delta time zeroed, which save_recording rewrites anyway."""

	return message.copy(time=0)
