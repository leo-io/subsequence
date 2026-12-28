"""Didactic example 02 - p.note_on and p.note_off raw note lifecycle.

Focuses exclusively on ``PatternBuilder.note_on()`` and
``PatternBuilder.note_off()``:

- ``p.note_on(pitch, beat, velocity=100)``: A raw Note On with no duration.
  Attack is decoupled from release and no gate length is managed for you.
- ``p.note_off(pitch, beat)``: The matching raw Note Off on the same channel
  and pitch.  Every ``note_on`` must be matched by a ``note_off`` (or a
  ``p.silence()``) or the note hangs.

Two lifecycles share one channel and one pitch (``C4`` = 60), 4/4 bars:

1. Intra-cycle gate (bars 1-8): ``note_on(60, 0.0, 96)`` paired with
   ``note_off(60, 0.5)`` in the same cycle - an eighth-note gate.
2. Cross-cycle sustain (bars 9-16): ``note_on(60, 0.0, 96)`` in cycle ``k``,
   two empty cycles, then ``note_off(60, 2.0)`` in cycle ``k + 2`` - a note
   ten beats long.  ``k`` is 8 and 12.

The rendered file is parsed back with ``mido`` and every Note On is checked
for an exactly matching Note Off at the expected beat.

Renders 16 bars to ``02_p_note_on.mid``.
"""

import pathlib

import mido

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHANNEL = 1
PITCH = 60
VELOCITY = 96
BAR = 4.0

composition = subsequence.Composition(bpm=120, key="C", scale="ionian", seed=42)


@composition.pattern(channel=CHANNEL, beats=4)
def lifecycle (p: subsequence.PatternBuilder) -> None:

	"""Switch from an intra-cycle gate to a cross-cycle sustain at bar 9."""

	if p.cycle < 8:
		p.note_on(PITCH, beat=0.0, velocity=VELOCITY)
		p.note_off(PITCH, beat=0.5)

	else:
		step = (p.cycle - 8) % 4

		if step == 0:
			p.note_on(PITCH, beat=0.0, velocity=VELOCITY)

		elif step == 2:
			p.note_off(PITCH, beat=2.0)


def check () -> None:

	"""Pair Note On / Note Off events from the file and assert their spans."""

	midi = mido.MidiFile(OUTPUT_MIDI)
	ppq = midi.ticks_per_beat
	now = 0
	open_at = {}
	spans = []

	for msg in mido.merge_tracks(midi.tracks):
		now += msg.time

		if msg.type == "note_on" and msg.velocity > 0:
			assert msg.note not in open_at, "note_on while already sounding"
			assert msg.velocity == VELOCITY
			open_at[msg.note] = now

		elif msg.type in ("note_off", "note_on") and msg.note in open_at:
			spans.append((open_at.pop(msg.note) / ppq, now / ppq))

	assert not open_at, "hanging note: %r" % open_at

	expected = [(c * BAR, c * BAR + 0.5) for c in range(8)]
	expected += [(32.0, 42.0), (48.0, 58.0)]

	assert len(spans) == len(expected), spans

	for (on, off), (exp_on, exp_off) in zip(spans, expected):
		assert abs(on - exp_on) < 1e-3 and abs(off - exp_off) < 1e-3, (on, off, exp_on, exp_off)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
	check()
	print("02_p_note_on: OK")
