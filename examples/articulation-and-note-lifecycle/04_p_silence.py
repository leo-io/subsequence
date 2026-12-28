"""Didactic example 04 - p.silence channel-wide note cut-off.

Focuses exclusively on ``PatternBuilder.silence()``:

- ``beat``: Position of the cut within the bar (default ``0.0``).  Emits
  **CC 123 (All Notes Off)** and **CC 120 (All Sound Off)** at that beat on
  the pattern's MIDI channel.  It affects every sounding note on the channel,
  not a single pitch.

Four-bar blocks alternate two phases; the pitches (``A2`` = 45 and ``E3`` =
52, overlapping) and the fresh attack (``C4`` = 60 at beat ``2.5``) stay fixed:

- Phase A (bars 1-4, 9-12): bar 1 starts both pitches with ``note_on``; bar 2
  calls ``p.silence(beat=0.0)``.  The raw note-ons are matched by the silence
  instead of by ``note_off``.
- Phase B (bars 5-8, 13-16): bar 1 starts both pitches with ``duration=8.0``;
  bar 2 calls ``p.silence(beat=2.0)`` mid-bar.

In both phases bar 2 then plays a fresh attack at ``beat=2.5`` to prove the
channel remains playable after the cut.

The rendered file is parsed back with ``mido`` to assert that both CCs appear
at the expected beats and that the fresh attack follows the cut.

Renders 16 bars to ``04_p_silence.mid``.
"""

import pathlib

import mido

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHANNEL = 1
BAR = 4.0
LOW, HIGH, ATTACK = 45, 52, 60

composition = subsequence.Composition(bpm=108, key="A", scale="aeolian", seed=42)


@composition.pattern(channel=CHANNEL, beats=4)
def cutoff (p: subsequence.PatternBuilder) -> None:

	"""Start two overlapping pitches, cut the channel, then attack again."""

	phase_b = (p.cycle // 4) % 2 == 1
	step = p.cycle % 4

	if step == 0:

		if phase_b:
			p.note(LOW, beat=0.0, velocity=80, duration=8.0)
			p.note(HIGH, beat=0.5, velocity=72, duration=8.0)

		else:
			p.note_on(LOW, beat=0.0, velocity=80)
			p.note_on(HIGH, beat=0.5, velocity=72)

	elif step == 1:
		p.silence(beat=2.0 if phase_b else 0.0)
		p.note(ATTACK, beat=2.5, velocity=96, duration=1.0)


def check () -> None:

	"""Assert CC 123 / CC 120 positions and the post-silence attack."""

	midi = mido.MidiFile(OUTPUT_MIDI)
	ppq = midi.ticks_per_beat
	now = 0
	cc123 = []
	cc120 = []
	attacks = []

	for msg in mido.merge_tracks(midi.tracks):
		now += msg.time

		if msg.type == "control_change" and msg.control == 123:
			cc123.append(now / ppq)

		elif msg.type == "control_change" and msg.control == 120:
			cc120.append(now / ppq)

		elif msg.type == "note_on" and msg.velocity > 0 and msg.note == ATTACK:
			attacks.append(now / ppq)

	expected_cuts = [1 * BAR + 0.0, 5 * BAR + 2.0, 9 * BAR + 0.0, 13 * BAR + 2.0]
	expected_attacks = [c * BAR + 2.5 for c in (1, 5, 9, 13)]

	assert len(cc123) == len(cc120) == 4, (cc123, cc120)
	assert all(abs(a - b) < 1e-3 for a, b in zip(cc123, expected_cuts)), cc123
	assert all(abs(a - b) < 1e-3 for a, b in zip(cc120, expected_cuts)), cc120
	assert all(abs(a - b) < 1e-3 for a, b in zip(attacks, expected_attacks)), attacks
	assert all(a > c for a, c in zip(attacks, cc123)), "attack must follow the silence"


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
	check()
	print("04_p_silence: OK")
