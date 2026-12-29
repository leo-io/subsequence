"""Guide example 16 - MIDI clock send and follow synchronisation modes.

Provides separate ``build_sender()`` (``clock_output(True)``) and
``build_follower()`` (``midi_input(..., clock_follow=True)``) setups so
outgoing clock ticks and incoming clock following can be configured and
verified independently.

Run: ``uv run python examples/synchronisation/midi_clock.py``
Inputs: set ``SUBSEQUENCE_CLOCK_MODE=follow`` and ``SUBSEQUENCE_MIDI_IN`` to
follow an external MIDI clock source.
Expected output: plays a steady pulse while either sending MIDI clock ticks
or following an incoming clock stream.
"""

import os

import subsequence
import subsequence.constants.instruments.gm_drums as gm_drums

CLOCK_MODE = os.environ.get("SUBSEQUENCE_CLOCK_MODE", "send")
CLOCK_INPUT_DEVICE = os.environ.get("SUBSEQUENCE_MIDI_IN", "*Clock*")


def _attach_groove (comp: subsequence.Composition) -> None:

	"""Register a tight pulse so clock lock is immediately audible."""

	@comp.pattern(channel=10, beats=4, drum_note_map=gm_drums.GM_DRUM_MAP)
	def pulse (p: subsequence.PatternBuilder) -> None:

		"""Four-on-the-floor kick and offbeat closed hats."""

		p.hit_steps("kick_1", [0, 4, 8, 12], velocity=(94, 106), duration=0.2)
		p.hit_steps("hi_hat_closed", [2, 6, 10, 14], velocity=(60, 76), duration=0.1)


def build_sender () -> subsequence.Composition:

	"""Build a composition that transmits MIDI clock ticks."""

	comp = subsequence.Composition(bpm=120, key="E", scale="minor")
	comp.clock_output(True)
	_attach_groove(comp)
	return comp


def build_follower () -> subsequence.Composition:

	"""Build a composition that follows an external MIDI clock input."""

	comp = subsequence.Composition(bpm=120, key="E", scale="minor")
	comp.midi_input(CLOCK_INPUT_DEVICE, clock_follow=True, name="clock_in")
	_attach_groove(comp)
	return comp


composition = build_follower() if CLOCK_MODE == "follow" else build_sender()


if __name__ == "__main__":

	print(f"MIDI clock mode: {CLOCK_MODE}")
	composition.play()
