"""Guide example 15 - live-coding console attached to a running composition.

Starts ``composition.live()`` so a second terminal can inspect, mute, restore
and tweak the running groove without restarting playback.

Second-terminal command::

    uv run python -m subsequence.live_client

Once connected, try::

    composition.mute("hats")
    composition.unmute("hats")

Run: ``uv run python examples/live-coding/live_console.py``
Inputs: local TCP connections on port 5555 (default).
Expected output: plays a steady E minor drum groove while accepting live
evaluation commands.
"""

import subsequence
import subsequence.constants.instruments.gm_drums as gm_drums

composition = subsequence.Composition(bpm=120, key="E", scale="minor")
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

	"""Steady four-on-the-floor kick."""

	p.hit_steps("kick_1", [0, 4, 8, 12], velocity=(96, 108), duration=0.2)


@composition.pattern(channel=10, beats=4, drum_note_map=gm_drums.GM_DRUM_MAP)
def snare (p: subsequence.PatternBuilder) -> None:

	"""Five-pulse Euclidean snare."""

	pulses = int(p.param("pulses", default=5))
	p.euclidean("snare_1", pulses, velocity=(74, 90), duration=0.14)


@composition.pattern(channel=10, beats=4, drum_note_map=gm_drums.GM_DRUM_MAP)
def hats (p: subsequence.PatternBuilder) -> None:

	"""Eighth-note closed hats ready to be muted and restored live."""

	p.hit_steps("hi_hat_closed", range(0, 16, 2), velocity=(60, 76), duration=0.1)


if __name__ == "__main__":

	composition.live()
	print("Live console active. In a second terminal run:")
	print("  uv run python -m subsequence.live_client")
	composition.play()
