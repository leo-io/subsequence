"""Use one modulation wheel for filter cutoff and arpeggio density.

CC1 on channel 1 forwards to CC74 immediately. The same value maps to
3 through 11 Euclidean hits at the next pattern rebuild. Without --live
the eight-bar preview supplies density changes only.

Run: ``uv run python examples/midi-and-external-modulation/10_dual_cc_control.py``
For live use append ``--live "My Controller" "My Synth"`` with your MIDI port names.
"""

import argparse
import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

ports = None
if __name__ == "__main__":
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument("--live", nargs=2, metavar=("INPUT", "OUTPUT"), help="Play using these MIDI ports.")
	ports = parser.parse_args().live

composition = subsequence.Composition(output_device=ports[1] if ports else None, bpm=116, key="C", scale="minor", seed=42)
composition.harmony(progression=["Cm7", "Abmaj7", "Fm7", "G7"], cycle_beats=4)

# Same CC1 knob drives two independent paths:
# 1) rebuild-time data parameter for rhythmic density
composition.cc_map(1, "density", channel=1, min_val=3, max_val=11)
# 2) instant real-time forward to filter cutoff (CC74)
composition.cc_forward(1, "cc:74", channel=1, output_channel=1, mode="instant")


@composition.pattern(channel=1, beats=4)
def arp (p, chord):

	"""Euclidean chord-tone arpeggio whose density reads p.data['density']."""

	density = int(round(p.data.get("density", 5)))
	tones = chord.tones(root=60, count=4)
	rhythm = p.scratch("arp_rhythm").euclidean(60, density)
	for i, note in enumerate(rhythm.placed()):
		beat = note.position / p.ppqn
		p.note(tones[i % len(tones)], beat=beat, duration=0.2, velocity=(74, 92))


def simulate_knob_sweep (bar_index: int) -> None:

	"""Simulate cc_map() updating composition.data['density'] between bars."""

	if bar_index == 2:
		composition.data["density"] = 7.0
	elif bar_index == 4:
		composition.data["density"] = 11.0
	elif bar_index == 6:
		composition.data["density"] = 3.0


if __name__ == "__main__":

	if ports:
		composition.midi_input(ports[0])
		composition.play()
	else:
		composition.on_event("bar", simulate_knob_sweep)
		composition.render(bars=8, filename=OUTPUT_MIDI, split_channels=False)
