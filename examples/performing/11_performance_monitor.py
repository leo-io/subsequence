"""Example 11 - once-per-bar live performance monitor.

Combines ``on_event("bar", ...)``, ``running_patterns``,
``current_chord()``, ``get_tweaks()``, ``tweak()``, ``clear_tweak()``, and
``unregister()`` into a concise once-per-bar status display that makes every
mid-playback state change visible.

Listen for:
- Bars 1-2: kick, 5-pulse snare, hats, and bass.
- Bars 3-4: snare jumps to 9 pulses (visible in the overrides column).
- Bars 5-6: hats unregistered and snare restored to 5 pulses.

Run: ``uv run python examples/performing/11_performance_monitor.py``
Inputs: none.
Expected output: renders 6 bars to ``11_performance_monitor.mid`` and prints
the active patterns, sounding chord, and tweaks on every bar.
"""

import pathlib

import subsequence
import subsequence.constants.instruments.gm_drums as gm_drums

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

composition = subsequence.Composition(bpm=118, key="C", scale="minor", seed=42)
composition.harmony(progression=["Cm7", "Abmaj7", "Fm7", "G7"], cycle_beats=4)


@composition.pattern(channel=10, beats=4, drum_note_map=gm_drums.GM_DRUM_MAP)
def kick (p):

	"""Steady kick foundation."""

	p.hit_steps("kick_1", [0, 4, 8, 12], velocity=(96, 108), duration=0.2)


@composition.pattern(channel=10, beats=4, drum_note_map=gm_drums.GM_DRUM_MAP)
def snare (p):

	"""Euclidean snare controlled by a temporary pulses tweak."""

	pulses = int(p.param("pulses", default=5))
	p.euclidean("snare_1", pulses, velocity=(74, 92), duration=0.14)


@composition.pattern(channel=10, beats=4, drum_note_map=gm_drums.GM_DRUM_MAP)
def hats (p):

	"""Eighth-note closed hats removed late in the take."""

	p.hit_steps("hi_hat_closed", range(0, 16, 2), velocity=(58, 74), duration=0.08)


@composition.pattern(channel=2, beats=4)
def bass (p, chord):

	"""Sustained bass root under each harmony change."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.5, velocity=(84, 96))


def monitor (bar_index: int) -> None:

	"""Apply scripted cues and print a one-line bar monitor."""

	if bar_index == 2:
		composition.tweak("snare", pulses=9)
	elif bar_index == 4:
		composition.clear_tweak("snare", "pulses")
		composition.unregister("hats")

	chord = composition.current_chord()
	chord_name = chord.name() if chord is not None else "None"
	active = list(composition.running_patterns)
	overrides = {name: composition.get_tweaks(name) for name in active if composition.get_tweaks(name)}
	print(f"bar {bar_index:2d} | chord={chord_name:<7s} | paused={composition.is_paused} | active={active} | tweaks={overrides}")


composition.on_event("bar", monitor)


if __name__ == "__main__":

	composition.render(bars=6, filename=OUTPUT_MIDI, split_channels=False)
