"""Guide example 17 - live keyboard arpeggiator with CC 74 velocity control.

Maps incoming MIDI CC 74 to ``composition.data["arp_velocity"]`` with
``cc_map()``, enables live held-note tracking with ``note_input()``, and
arpeggiates ``p.held_notes()``. When all keys are released, the arpeggiator
falls silent while a quiet kick pulse keeps time.

Run: ``uv run python examples/midi-and-external-modulation/keyboard_arp.py``
Inputs: MIDI keyboard notes and CC 74 messages on the configured input port.
Expected output: arpeggiates held notes with velocity driven by CC 74 over a
steady pulse.
"""

import os

import subsequence
import subsequence.constants.instruments.gm_drums as gm_drums

INPUT_DEVICE = os.environ.get("SUBSEQUENCE_MIDI_IN", "*Keyboard*")

composition = subsequence.Composition(bpm=120, key="E", scale="minor")
composition.midi_input(INPUT_DEVICE, name="keyboard")
composition.cc_map(74, "arp_velocity", min_val=0.25, max_val=1.0)
composition.note_input(release_ms=30.0, latch=False)
composition.data["arp_velocity"] = 0.7


@composition.pattern(channel=1, beats=4)
def keyboard_arp (p: subsequence.PatternBuilder) -> None:

	"""Arpeggiate currently held notes; stay silent when no keys are pressed."""

	held = p.held_notes()
	if not held:
		return

	velocity = round(float(p.data.get("arp_velocity", 0.7)) * 120)
	p.arpeggio(held, spacing=0.25, duration=0.18, velocity=max(1, min(127, velocity)), direction="low_to_high")


@composition.pattern(channel=10, beats=4, drum_note_map=gm_drums.GM_DRUM_MAP)
def pulse (p: subsequence.PatternBuilder) -> None:

	"""Quiet backing pulse so timing stays clear while keys are released."""

	p.hit_steps("kick_1", [0, 4, 8, 12], velocity=(62, 74), duration=0.15)


if __name__ == "__main__":

	print("Hold notes on your MIDI keyboard to arpeggiate; turn CC 74 for velocity.")
	composition.play()
