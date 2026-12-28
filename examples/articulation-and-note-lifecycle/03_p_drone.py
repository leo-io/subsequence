"""Didactic example 03 - p.drone and p.drone_off sustained pedal tones.

Focuses exclusively on ``PatternBuilder.drone()`` and
``PatternBuilder.drone_off()``:

- ``p.drone(pitch, beat=0.0, velocity=100)``: A musical alias for ``note_on``
  that starts a note with no end - a pedal tone or harmonic anchor.
- ``p.drone_off(pitch)``: An alias for ``note_off`` placed strictly at beat
  ``0.0``.

Spec deviation note: the readme lists ``beat, velocity`` alongside
``drone_off``, but the real signature takes ``pitch`` only (checked with
``inspect`` below).  Use ``p.note_off(pitch, beat)`` when a release must land
off the downbeat.

Two drones across eight bars:

1. ``p.drone(45, beat=0.0, velocity=82)`` (A2) on cycle 0, empty cycles 1-3,
   ``p.drone_off(45)`` at the start of cycle 4 (16 beats).
2. ``p.drone(52, beat=1.5, velocity=64)`` (E3, a fifth above) on cycle 4,
   released by ``p.drone_off(52)`` on cycle 7 (sounding from beat 17.5 to
   beat 28.0).

The rendered file is parsed back with ``mido`` to assert exact onset and
release beats and that nothing hangs.

Renders 8 bars to ``03_p_drone.mid``.
"""

import inspect
import pathlib

import mido

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHANNEL = 1
BAR = 4.0

composition = subsequence.Composition(bpm=96, key="A", scale="aeolian", seed=42)


@composition.pattern(channel=CHANNEL, beats=4)
def pedal (p: subsequence.PatternBuilder) -> None:

	"""Hold an A2 drone for four bars, then an E3 drone entering off the beat."""

	if p.cycle == 0:
		p.drone(45, beat=0.0, velocity=82)

	elif p.cycle == 4:
		p.drone_off(45)
		p.drone(52, beat=1.5, velocity=64)

	elif p.cycle == 7:
		p.drone_off(52)


def check () -> None:

	"""Assert the drone_off signature and the rendered lifecycle."""

	assert list(inspect.signature(subsequence.PatternBuilder.drone_off).parameters) == ["self", "pitch"]

	midi = mido.MidiFile(OUTPUT_MIDI)
	ppq = midi.ticks_per_beat
	now = 0
	open_at = {}
	spans = {}

	for msg in mido.merge_tracks(midi.tracks):
		now += msg.time

		if msg.type == "note_on" and msg.velocity > 0:
			open_at[msg.note] = (now / ppq, msg.velocity)

		elif msg.type in ("note_off", "note_on") and msg.note in open_at:
			on, velocity = open_at.pop(msg.note)
			spans[msg.note] = (on, now / ppq, velocity)

	assert not open_at, "hanging drone: %r" % open_at
	assert spans[45] == (0.0, 4 * BAR, 82), spans[45]

	on, off, velocity = spans[52]
	assert abs(on - (4 * BAR + 1.5)) < 1e-3 and abs(off - 7 * BAR) < 1e-3 and velocity == 64, spans[52]


if __name__ == "__main__":

	composition.render(bars=8, filename=OUTPUT_MIDI, split_channels=False)
	check()
	print("03_p_drone: OK")
