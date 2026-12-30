"""Example 10 - live pattern removal with unregister() and running_patterns.

Registers three layers (``kick``, ``hats``, and ``bass``), then removes
``hats`` at bar 3 via ``composition.unregister("hats")`` while ``kick`` and
``bass`` continue playing. Inspect both line-ups with
``composition.running_patterns``.

Listen for:
- Bars 1-2: kick, closed hats, and bass.
- Bars 3-6: hats dropped permanently; kick and bass continue.

Run: ``uv run python examples/performing/10_pattern_removal.py``
Inputs: none.
Expected output: renders 6 bars to ``10_pattern_removal.mid`` and prints
``running_patterns`` before and after ``unregister("hats")``.
"""

import pathlib

import subsequence
import subsequence.constants.instruments.gm_drums as gm_drums

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

composition = subsequence.Composition(bpm=120, key="E", scale="minor", seed=42)
composition.harmony(progression=["Em", "C", "G", "D"], cycle_beats=4)


@composition.pattern(channel=10, beats=4, drum_note_map=gm_drums.GM_DRUM_MAP)
def kick (p):

	"""Kick anchor that keeps running after hats are removed."""

	p.hit_steps("kick_1", [0, 4, 8, 12], velocity=(96, 108), duration=0.2)


@composition.pattern(channel=10, beats=4, drum_note_map=gm_drums.GM_DRUM_MAP)
def hats (p):

	"""Closed hats removed live at bar 3."""

	p.hit_steps("hi_hat_closed", range(0, 16, 2), velocity=(60, 76), duration=0.08)


@composition.pattern(channel=2, beats=4)
def bass (p, chord):

	"""Bass line that continues after hats are removed."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.5, velocity=(82, 94))


def cues (bar_index: int) -> None:

	"""Show the active patterns around the bar 3 change."""

	if bar_index == 2:
		print(list(composition.running_patterns))
		composition.unregister("hats")
		print(list(composition.running_patterns))


composition.on_event("bar", cues)


if __name__ == "__main__":

	composition.render(bars=6, filename=OUTPUT_MIDI, split_channels=False)
