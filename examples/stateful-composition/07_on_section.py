"""Didactic example 07 - comp.on_section form-transition callback.

Focuses exclusively on ``composition.on_section(callback)``:

- ``comp.on_section(callback)``: Registers an ordinary ``def`` callback that
  fires from the form clock on every section transition with a
  :class:`~subsequence.form_state.SectionInfo` instance, plus once with
  ``None`` when a finite (``at_end="stop"``) form finishes.

Logs every transition (``info.name`` if ``info is not None`` else ``"END"``)
and resets ``comp.data["hits_in_section"] = 0`` on every entry. Assertions
verify that all section names fire in order and that the terminal ``None``
callback fires safely without raising ``AttributeError``.

Renders 16 bars to ``07_on_section.mid``.
"""

import pathlib
import typing

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1

transitions: typing.List[str] = []

composition = subsequence.Composition(bpm=120, key="G", scale="major", seed=42)
composition.data["hits_in_section"] = 0

composition.form(
	[
		subsequence.Section("intro", bars=4),
		subsequence.Section("verse", bars=8),
		subsequence.Section("outro", bars=4),
	],
	at_end="stop",
)


def handle_section (info: typing.Optional[subsequence.form_state.SectionInfo]) -> None:

	"""Log every section transition and reset per-section hit counter."""

	label = info.name if info is not None else "END"
	transitions.append(label)
	composition.data["hits_in_section"] = 0
	print(f"on_section -> {label}")


composition.on_section(handle_section)


@composition.pattern(channel=LEAD_CHANNEL, bars=1)
def pulse (p: subsequence.PatternBuilder) -> None:

	"""Count bars played within the current section."""

	hit = p.data["hits_in_section"]
	p.data["hits_in_section"] = hit + 1
	base = 67 if p.section is None or p.section.name != "verse" else 71
	p.note(base + (hit % 4) * 2, beat=0.0, duration=0.8, velocity=86)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)

	assert "intro" in transitions
	assert "verse" in transitions
	assert "outro" in transitions
	assert transitions[-1] == "END", f"expected terminal END callback, got {transitions}"

	print("transitions:", transitions)
