"""Guide example 14 - interactive hotkeys with pattern grid and key legend.

Binds six single-key performance actions over the shared seeded drum groove:
``m`` mute hats, ``u`` unmute hats, ``f`` queue a one-bar tom fill,
``d`` jump to drop, ``s`` tweak snare density from 5 to 7, and ``r`` queue
the outro for the next section boundary.

Run: ``uv run python examples/performing/hotkeys.py``
Inputs: optional terminal keyboard input during live playback.
Expected output: prints the key legend, displays the live pattern grid and
plays a four-section E minor groove.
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

	"""Euclidean snare whose density can be tweaked live with 's'."""

	pulses = int(p.param("pulses", default=5))
	p.euclidean("snare_1", pulses, velocity=(74, 90), duration=0.14)


@composition.pattern(channel=10, beats=4, drum_note_map=gm_drums.GM_DRUM_MAP)
def hats (p: subsequence.PatternBuilder) -> None:

	"""Eighth-note closed hats toggled with 'm' and 'u'."""

	p.hit_steps("hi_hat_closed", range(0, 16, 2), velocity=(60, 76), duration=0.1)


def tom_fill (p: subsequence.PatternBuilder) -> None:

	"""Descending one-bar tom fill queued by 'f'."""

	p.sequence(
		steps=[0, 2, 4, 6, 8, 10, 12, 14],
		pitches=["high_tom", "high_tom", "high_mid_tom", "high_mid_tom", "low_mid_tom", "low_mid_tom", "low_tom", "low_tom"],
		grid=16,
		velocities=(82, 104),
		durations=0.2,
	)


composition.hotkey("m", lambda: composition.mute("hats"), label="mute hats")
composition.hotkey("u", lambda: composition.unmute("hats"), label="unmute hats")
composition.hotkey("f", lambda: composition.trigger(tom_fill, channel=10, beats=4, quantize=4, drum_note_map=gm_drums.GM_DRUM_MAP), label="queue tom fill")
composition.hotkey("d", lambda: composition.form_jump("drop"), label="jump to drop")
composition.hotkey("s", lambda: composition.tweak("snare", pulses=7), label="snare pulses -> 7")
composition.hotkey("r", lambda: composition.form_next("outro"), label="queue outro")


KEY_LEGEND = (
	"Hotkeys: [m] mute hats  [u] unmute hats  [f] tom fill (quantize=4)  "
	"[d] jump to drop  [s] snare 5->7  [r] queue outro"
)


if __name__ == "__main__":

	print(KEY_LEGEND)
	composition.display(grid=True, grid_scale=1.0)
	composition.play()
