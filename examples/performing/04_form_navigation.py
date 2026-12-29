"""Guide example 13 - comparing immediate form_jump() and queued form_next().

Renders 12 bars of the same seeded form twice: once requesting
``composition.form_jump("drop")`` at bar 2 (takes effect at the next pattern
rebuild) and once requesting ``composition.form_next("drop")`` at bar 2
(waits for the natural section boundary). Logs both section timelines.

Run: ``uv run python examples/performing/04_form_navigation.py``
Inputs: none.
Expected output: writes ``04_form_navigation.mid`` and
``04_form_navigation_queued.mid`` and prints both section timelines.
"""

import pathlib
import typing

import subsequence
import subsequence.constants.instruments.gm_drums as gm_drums

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))
QUEUED_MIDI = str(pathlib.Path(__file__).with_name("04_form_navigation_queued.mid"))
JUMP_TIMELINE: typing.List[str] = []
NEXT_TIMELINE: typing.List[str] = []


def _build_piece (mode: str, timeline: typing.List[str]) -> subsequence.Composition:

	"""Construct a shared seeded form demonstrating either form_jump or form_next."""

	comp = subsequence.Composition(bpm=120, key="E", scale="minor", seed=42)
	comp.form(
		sections=[
			subsequence.Section("intro", bars=4),
			subsequence.Section("build", bars=8),
			subsequence.Section("drop", bars=8),
			subsequence.Section("outro", bars=4),
		],
	)

	@comp.pattern(channel=10, beats=4, drum_note_map=gm_drums.GM_DRUM_MAP)
	def drums (p: subsequence.PatternBuilder) -> None:

		"""Log the active section on every bar and play a clear groove."""

		timeline.append(p.section.name if p.section else "none")
		p.hit_steps("kick_1", [0, 4, 8, 12], velocity=(94, 106), duration=0.2)
		if p.section and p.section.name in ("build", "drop"):
			p.hit_steps("hi_hat_closed", range(0, 16, 2), velocity=(58, 72), duration=0.1)

	def cue_navigation (p: object) -> None:

		"""Request 'drop' during bar 2 using either immediate jump or queued next."""

		cycle = getattr(p, "cycle", 0)
		if cycle == 1:
			if mode == "jump":
				comp.form_jump("drop")
			else:
				comp.form_next("drop")

	comp.schedule(cue_navigation, cycle_beats=4)
	return comp


composition = _build_piece("jump", JUMP_TIMELINE)
queued_composition = _build_piece("next", NEXT_TIMELINE)


if __name__ == "__main__":

	composition.render(bars=12, filename=OUTPUT_MIDI, split_channels=False)
	queued_composition.render(bars=12, filename=QUEUED_MIDI, split_channels=False)
	print(f"form_jump timeline: {JUMP_TIMELINE[:12]}")
	print(f"form_next timeline: {NEXT_TIMELINE[:12]}")
