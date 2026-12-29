"""Guide example 11 - muting and restoring a pattern without stopping the kick.

Schedules ``composition.mute("hats")`` and ``composition.unmute("hats")`` on
specific bars while the four-on-the-floor kick plays uninterrupted across
all eight bars.

Run: ``uv run python examples/performing/02_mute_unmute.py``
Inputs: none.
Expected output: renders 8 bars to ``02_mute_unmute.mid`` with hats silenced
on bars 3-4 and restored on bar 5, while the kick continues throughout.
"""

import pathlib

import subsequence
import subsequence.constants.instruments.gm_drums as gm_drums

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

composition = subsequence.Composition(bpm=120, key="E", scale="minor", seed=42)
composition.form(
	sections=[
		subsequence.Section("intro", bars=4),
		subsequence.Section("build", bars=8),
		subsequence.Section("drop", bars=8),
		subsequence.Section("outro", bars=4),
	],
)


@composition.pattern(channel=10, beats=4, drum_note_map=gm_drums.GM_DRUM_MAP)
def kick (p: subsequence.PatternBuilder) -> None:

	"""Steady kick that plays continuously regardless of hat mutes."""

	p.hit_steps("kick_1", [0, 4, 8, 12], velocity=(96, 108), duration=0.2)


@composition.pattern(channel=10, beats=4, drum_note_map=gm_drums.GM_DRUM_MAP)
def hats (p: subsequence.PatternBuilder) -> None:

	"""Eighth-note closed hats muted and restored by scheduled cues."""

	p.hit_steps("hi_hat_closed", range(0, 16, 2), velocity=(62, 78), duration=0.1)


def cue_mutes (p: object) -> None:

	"""Mute hats for bars 3-4 and restore them on bar 5."""

	cycle = getattr(p, "cycle", 0)
	if cycle == 2:
		composition.mute("hats")
	elif cycle == 4:
		composition.unmute("hats")


composition.schedule(cue_mutes, cycle_beats=4)


if __name__ == "__main__":

	composition.render(bars=8, filename=OUTPUT_MIDI, split_channels=False)
	print(f"Rendered 8 bars (hats muted bars 3-4, restored bar 5) to {OUTPUT_MIDI}")
