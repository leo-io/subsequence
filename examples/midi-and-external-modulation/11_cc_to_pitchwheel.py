"""Bend a sustained C with the modulation wheel on channel 1.

Queued CC1 values 0 and 127 produce pitchwheel values -8192 and 8191.
CC1 at 64 is near centre. The synth sets the bend range in semitones.
Without --live the four-bar preview uses written bends ending at zero.

Run: ``uv run python examples/midi-and-external-modulation/11_cc_to_pitchwheel.py``
For live use append ``--live "My Controller" "My Synth"`` with your MIDI port names.
"""

import argparse
import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))
CHANNEL = 1

ports = None
if __name__ == "__main__":
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument("--live", nargs=2, metavar=("INPUT", "OUTPUT"), help="Play using these MIDI ports.")
	ports = parser.parse_args().live

composition = subsequence.Composition(output_device=ports[1] if ports else None, bpm=96, key="C", scale="minor", seed=42)
composition.cc_forward(1, "pitchwheel", channel=CHANNEL, output_channel=CHANNEL, mode="queued")


@composition.pattern(channel=CHANNEL, beats=4)
def drone_line (p):

	"""Sustained C4 line with bends supplied by the wheel during playback."""

	p.note(60, beat=0.0, duration=3.8, velocity=84)
	if ports:
		return
	if p.cycle == 1:
		p.pitch_bend(-1.0, beat=0.0)
	elif p.cycle == 2:
		p.pitch_bend(1.0, beat=0.0)
	elif p.cycle == 3:
		p.pitch_bend(0.0, beat=0.0)


if __name__ == "__main__":

	if ports:
		composition.midi_input(ports[0])
		composition.play()
	else:
		composition.render(bars=4, filename=OUTPUT_MIDI, split_channels=False)
