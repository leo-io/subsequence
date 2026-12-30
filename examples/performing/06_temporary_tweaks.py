"""Example 06 - temporary parameter tweaks with tweak(), get_tweaks(), and clear_tweak().

Overrides the snare pattern's Euclidean pulse count during playback, inspects
the active override dictionary via ``get_tweaks()``, then clears it with
``clear_tweak()`` so the original rhythm returns.

Listen for:
- Bars 1-2: default 5-pulse Euclidean snare.
- Bars 3-4: denser 9-pulse Euclidean snare while the tweak is active.
- Bars 5-6: return to the original 5-pulse snare after ``clear_tweak()``.

Run: ``uv run python examples/performing/06_temporary_tweaks.py``
Inputs: none.
Expected output: renders 6 bars to ``06_temporary_tweaks.mid`` and displays
the active snare overrides when the tweak is applied and cleared.
"""

import pathlib

import subsequence
import subsequence.constants.instruments.gm_drums as gm_drums

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

composition = subsequence.Composition(bpm=120, key="E", scale="minor", seed=42)


@composition.pattern(channel=10, beats=4, drum_note_map=gm_drums.GM_DRUM_MAP)
def kick (p):

	"""Steady four-on-the-floor anchor."""

	p.hit_steps("kick_1", [0, 4, 8, 12], velocity=(96, 108), duration=0.2)


@composition.pattern(channel=10, beats=4, drum_note_map=gm_drums.GM_DRUM_MAP)
def snare (p):

	"""Euclidean snare whose pulse count can be tweaked temporarily."""

	pulses = int(p.param("pulses", default=5))
	p.euclidean("snare_1", pulses, velocity=(76, 94), duration=0.14)


def cues (bar_index: int) -> None:

	"""Apply the tweak at bar 3 and clear it at bar 5."""

	if bar_index == 2:
		composition.tweak("snare", pulses=9)
	elif bar_index == 4:
		composition.clear_tweak("snare", "pulses")
	else:
		return
	print(composition.get_tweaks("snare"))


composition.on_event("bar", cues)


if __name__ == "__main__":

	composition.render(bars=6, filename=OUTPUT_MIDI, split_channels=False)
