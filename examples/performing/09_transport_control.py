"""Pause and resume a live progression with terminal hotkeys.

Run: ``uv run python examples/performing/09_transport_control.py --live``
Inputs: an interactive terminal and a MIDI output for live playback.
Press p to release sounding notes and hold the clock. Press r to continue
from the same position. Released notes wait for their next onset. Use Ctrl+C
to stop. The terminal listener stays active while the musical clock is held.

Omit ``--live`` to render four uninterrupted bars to ``09_transport_control.mid``
without hardware. Offline rendering ignores pause requests.
"""

import argparse
import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

composition = subsequence.Composition(bpm=112, key="C", scale="minor", seed=42)
composition.harmony(progression=["Cm", "Ab", "Fm", "G"], cycle_beats=4)


@composition.pattern(channel=1, beats=4)
def pad (p, chord):

	"""Sustain each chord until its gate ends or playback pauses."""

	p.chord(chord, root=60, count=4, velocity=(66, 82), legato=0.9)


@composition.pattern(channel=2, beats=4)
def bass (p, chord):

	"""Steady pulse bass."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.5, velocity=(84, 96))


if __name__ == "__main__":

	parser = argparse.ArgumentParser(description="Play with transport hotkeys or render a four-bar preview.")
	parser.add_argument("--live", action="store_true", help="Enable live MIDI playback and terminal hotkeys.")
	if parser.parse_args().live:
		composition.hotkeys()
		# Resume must be immediate because a paused clock cannot reach a future bar.
		composition.hotkey("p", composition.pause, label="pause")
		composition.hotkey("r", composition.resume, label="resume")
		print("p = pause, r = resume, Ctrl+C = stop")
		composition.play()
	else:
		composition.render(bars=4, filename=OUTPUT_MIDI, split_channels=False)
