"""Example 12 - custom CC mapping callable with restricted cutoff range.

Uses a callable passed to ``composition.cc_forward(1, mapper)`` to clamp and
rescale incoming CC1 (0..127) into a musical filter cutoff window (CC74 values
40..100). Prints the exact output message for minimum (0), midpoint (64), and
maximum (127) input.

Live routing forwards CC1 on channel 1 to CC74 on the same channel.

Run: ``uv run python examples/midi-and-external-modulation/12_custom_cc_mapping.py``
Inputs: none for the offline mapping preview.
Expected output: prints exact mapped CC74 messages for inputs 0, 64, and 127
and renders 4 bars to ``12_custom_cc_mapping.mid``.
"""

import pathlib
import typing

import mido
import subsequence
import subsequence.midi as midi

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))
CUTOFF_CC = 74
CUTOFF_MIN = 40
CUTOFF_MAX = 100


def map_cutoff (value: int, channel: int) -> typing.Optional[mido.Message]:

	"""Rescale incoming 0..127 CC value into the restricted 40..100 CC74 window."""

	clamped = max(0, min(127, int(value)))
	scaled = CUTOFF_MIN + round((clamped / 127.0) * (CUTOFF_MAX - CUTOFF_MIN))
	return midi.cc(CUTOFF_CC, scaled, channel=channel)


composition = subsequence.Composition(bpm=108, key="C", scale="minor", seed=42)
composition.cc_forward(1, map_cutoff, channel=1, output_channel=1, mode="instant")


@composition.pattern(channel=1, beats=4)
def chords (p):

	"""Simple sustained triad for auditioning the restricted cutoff window."""

	p.chord(subsequence.parse_chord("Cm7"), root=60, count=4, beat=0.0, duration=3.8, velocity=76)


if __name__ == "__main__":

	composition.render(bars=4, filename=OUTPUT_MIDI, split_channels=False)
	print(f"Custom CC1 -> CC{CUTOFF_CC} mapping (range {CUTOFF_MIN}..{CUTOFF_MAX}):")
	for raw, label in ((0, "minimum"), (64, "midpoint"), (127, "maximum")):
		msg = map_cutoff(raw, channel=0)
		print(f"  input CC1={raw:3d} ({label:<8s}) -> {msg}")
