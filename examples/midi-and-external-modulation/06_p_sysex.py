"""Didactic example 06 - p.sysex scheduled System Exclusive messages.

Focuses on ``PatternBuilder.sysex()`` and its parameters:

- ``data``: Inner SysEx payload as ``bytes`` or ``List[int]``, with every byte
  strictly 7-bit (``0..127``). **Do NOT include ``0xF0`` / ``0xF7`` framing
  bytes** - ``mido`` adds them automatically.
- ``beat``: Beat position within the pattern (default ``0.0``).

Demonstrates a non-commercial manufacturer payload as ``List[int]`` at
``beat=0.0`` and a ``bytes`` payload at ``beat=2.0``, and verifies that
out-of-range bytes (including ``0xF0``, ``0xF7``, or ``-1``) raise
``ValueError``.

Renders 16 bars to ``06_p_sysex.mid``.
"""

import pathlib

import mido
import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

SYNTH_CHANNEL = 1
LIST_PAYLOAD = [0x7D, 0x01, 0x02, 0x03]
BYTES_PAYLOAD = bytes([0x7D, 0x04, 0x05, 0x06])

composition = subsequence.Composition(bpm=120, key="G", scale="major", seed=42)
composition.harmony(style="pop_major", cycle_beats=4, key_pull=0.3)

# Verify valid List[int] / bytes payloads and ValueError on invalid framing/bytes.
probe = subsequence.pattern.Pattern(channel=1, length=4)
probe_builder = subsequence.PatternBuilder(probe, cycle=0)
probe_builder.sysex(LIST_PAYLOAD, beat=0.0)
probe_builder.sysex(BYTES_PAYLOAD, beat=2.0)
assert len(probe.cc_events) == 2
assert probe.cc_events[0].message_type == "sysex"
assert probe.cc_events[0].data == bytes(LIST_PAYLOAD)
assert probe.cc_events[1].data == BYTES_PAYLOAD

for bad in ([0xF0, 0x7D, 0x01, 0xF7], [0x7D, 128], [0x7D, -1]):
	try:
		probe_builder.sysex(bad, beat=0.0)
		raise AssertionError(f"Expected ValueError for invalid sysex payload {bad!r}")
	except ValueError:
		pass


@composition.pattern(channel=SYNTH_CHANNEL, beats=4)
def sysex_part (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Schedule List[int] and bytes SysEx messages alongside a simple chord."""

	p.sysex(LIST_PAYLOAD, beat=0.0)
	p.sysex(BYTES_PAYLOAD, beat=2.0)
	p.chord(chord.tones(root=55, count=3), beat=0.0, duration=3.5, velocity=78)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
	midi_file = mido.MidiFile(OUTPUT_MIDI)
	sysex_msgs = [
		msg for track in midi_file.tracks for msg in track
		if msg.type == "sysex"
	]
	assert len(sysex_msgs) > 0
	assert sysex_msgs[0].data == tuple(LIST_PAYLOAD)
	assert sysex_msgs[1].data == tuple(BYTES_PAYLOAD)
