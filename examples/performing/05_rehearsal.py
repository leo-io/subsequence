"""Guide exercise C - 24-bar scripted rehearsal of all six hotkey cues.

Executes the exact six performance actions from ``performing/hotkeys.py`` on
a deterministic 24-bar cue list: mute hats (bar 3), unmute hats (bar 5),
tweak snare density 5 -> 7 (bar 6), queue a one-bar tom fill (mid bar 7,
lands bar 8), jump to ``drop`` (bar 10) and queue ``outro`` (bar 12).

Run: ``uv run python examples/performing/05_rehearsal.py``
Inputs: none.
Expected output: renders 24 bars to ``05_rehearsal.mid`` and prints the
section timeline.
"""

import pathlib
import typing

import subsequence
import subsequence.constants.instruments.gm_drums as gm_drums

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))
SECTION_TIMELINE: typing.List[str] = []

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

	"""Steady kick foundation across the entire rehearsal."""

	SECTION_TIMELINE.append(p.section.name if p.section else "none")
	p.hit_steps("kick_1", [0, 4, 8, 12], velocity=(96, 108), duration=0.2)


@composition.pattern(channel=10, beats=4, drum_note_map=gm_drums.GM_DRUM_MAP)
def snare (p: subsequence.PatternBuilder) -> None:

	"""Euclidean snare whose density rises from five to seven pulses."""

	pulses = int(p.param("pulses", default=5))
	p.euclidean("snare_1", pulses, velocity=(74, 90), duration=0.14)


@composition.pattern(channel=10, beats=4, drum_note_map=gm_drums.GM_DRUM_MAP)
def hats (p: subsequence.PatternBuilder) -> None:

	"""Eighth-note closed hats muted and restored during the intro/build."""

	p.hit_steps("hi_hat_closed", range(0, 16, 2), velocity=(60, 76), duration=0.1)


def tom_fill (p: subsequence.PatternBuilder) -> None:

	"""One-bar descending tom fill entering the drop."""

	p.sequence(
		steps=[0, 2, 4, 6, 8, 10, 12, 14],
		pitches=["high_tom", "high_tom", "high_mid_tom", "high_mid_tom", "low_mid_tom", "low_mid_tom", "low_tom", "low_tom"],
		grid=16,
		velocities=(82, 104),
		durations=0.2,
	)


def cue_sheet (p: object) -> None:

	"""Fire each of the six rehearsal actions on its written cue beat."""

	beat = getattr(p, "cycle", 0)
	if beat == 8:
		composition.mute("hats")
	elif beat == 16:
		composition.unmute("hats")
	elif beat == 20:
		composition.tweak("snare", pulses=7)
	elif beat == 25:
		composition.trigger(tom_fill, channel=10, beats=4, quantize=4, drum_note_map=gm_drums.GM_DRUM_MAP)
	elif beat == 36:
		composition.form_jump("drop")
	elif beat == 44:
		composition.form_next("outro")


composition.schedule(cue_sheet, cycle_beats=1)


if __name__ == "__main__":

	composition.render(bars=24, filename=OUTPUT_MIDI, split_channels=False)
	print(f"Rehearsal sections: {SECTION_TIMELINE[:24]}")
