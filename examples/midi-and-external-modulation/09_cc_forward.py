"""Forward the modulation wheel directly to filter cutoff.

On MIDI channel 1, CC1 becomes CC74 with the same value immediately.
Move the wheel over the sustained pad to hear changes between rebuilds.
Without --live the four-bar preview contains only the pad.

Run: ``uv run python examples/midi-and-external-modulation/09_cc_forward.py``
For live use append ``--live "My Controller" "My Synth"`` with your MIDI port names.
"""

import argparse
import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))
IN_CHANNEL = 1
OUT_CHANNEL = 1

ports = None
if __name__ == "__main__":
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument("--live", nargs=2, metavar=("INPUT", "OUTPUT"), help="Play using these MIDI ports.")
	ports = parser.parse_args().live

composition = subsequence.Composition(output_device=ports[1] if ports else None, bpm=108, key="C", scale="minor", seed=42)
composition.harmony(progression=["Cm7", "Abmaj7", "Fm7", "G7"], cycle_beats=4)

# Forward CC1 -> CC74 immediately on the MIDI input callback thread.
composition.cc_forward(
	1,
	"cc:74",
	channel=IN_CHANNEL,
	output_channel=OUT_CHANNEL,
	mode="instant",
)


@composition.pattern(channel=OUT_CHANNEL, beats=4)
def pad (p, chord):

	"""Sustained pad so continuous CC74 movement is audible between rebuilds."""

	p.chord(chord, root=60, count=4, beat=0.0, duration=3.9, velocity=(70, 82))


if __name__ == "__main__":

	if ports:
		composition.midi_input(ports[0])
		composition.play()
	else:
		composition.render(bars=4, filename=OUTPUT_MIDI, split_channels=False)
