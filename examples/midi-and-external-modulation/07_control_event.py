"""Didactic example 07 - ControlEvent reusable non-note control gestures.

Focuses on ``subsequence.ControlEvent`` and its parameters:

- ``beat``: Beat offset within the ``Motif``.
- ``signal``: Target control signal (e.g. ``subsequence.motifs.CC(74)``).
- ``start`` / ``end``: Starting value, and ending value for ramps. A discrete
  event has ``end=None`` and ``span=0.0``.
- ``span``: Ramp length in beats (``0.0`` for discrete events).
- ``shape``: Easing curve name (e.g. ``"linear"``, ``"ease_in_out"``).
- ``probability``: Execution probability in ``0.0..1.0`` (``1.0`` vs ``0.5``
  under fixed seed).
- ``shape_from`` / ``shape_to``: Fractions of the full gesture represented by
  this event; ``.is_partial`` is ``True`` only when sliced from a longer curve.

Attaches discrete and shaped-span ``ControlEvent`` instances to a ``Motif``
via ``Motif.from_events(..., controls=[...])``.

Renders 16 bars to ``07_control_event.mid``.
"""

import pathlib

import mido
import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1

composition = subsequence.Composition(bpm=120, key="C", scale="minor", seed=42)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)

cutoff_signal = subsequence.motifs.CC(74)

discrete_ev = subsequence.ControlEvent(
	beat=0.0,
	signal=cutoff_signal,
	start=36.0,
	end=None,
	span=0.0,
	probability=1.0,
)
ramp_ev = subsequence.ControlEvent(
	beat=0.5,
	signal=cutoff_signal,
	start=36.0,
	end=120.0,
	span=2.0,
	shape="ease_in_out",
	probability=1.0,
)
prob_ev = subsequence.ControlEvent(
	beat=2.75,
	signal=cutoff_signal,
	start=90.0,
	end=None,
	span=0.0,
	probability=0.5,
)
partial_ev = subsequence.ControlEvent(
	beat=0.5,
	signal=cutoff_signal,
	start=36.0,
	end=120.0,
	span=2.0,
	shape="ease_in_out",
	shape_from=0.25,
	shape_to=0.75,
)

assert discrete_ev.end is None and discrete_ev.span == 0.0
assert not discrete_ev.is_partial
assert not ramp_ev.is_partial
assert partial_ev.is_partial

note_events = [
	subsequence.MotifEvent(beat=0.0, pitch=60, velocity=86, duration=0.8),
	subsequence.MotifEvent(beat=1.0, pitch=63, velocity=80, duration=0.8),
	subsequence.MotifEvent(beat=2.0, pitch=67, velocity=84, duration=0.8),
	subsequence.MotifEvent(beat=3.0, pitch=70, velocity=88, duration=0.8),
]

control_motif = subsequence.Motif.from_events(
	note_events,
	length=4.0,
	controls=[discrete_ev, ramp_ev, prob_ev],
)
assert len(control_motif.controls) == 3


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def motif_with_controls (p: subsequence.PatternBuilder) -> None:

	"""Place the Motif carrying discrete, ramp, and probabilistic CC 74 controls."""

	p.motif(control_motif, fit=0.0)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
	midi_file = mido.MidiFile(OUTPUT_MIDI)
	cc74_msgs = [
		msg for track in midi_file.tracks for msg in track
		if msg.type == "control_change" and msg.control == 74
	]
	assert len(cc74_msgs) > 0
