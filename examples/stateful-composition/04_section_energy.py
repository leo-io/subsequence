"""Didactic example 04 - p.section and p.energy arrangement adaptation.

Focuses exclusively on ``PatternBuilder.section`` and
``PatternBuilder.energy``:

- ``p.section``: ``Optional[SectionInfo]`` describing the active form section
  (or ``None`` when no form is attached). Always guard ``p.section is not None``
  before reading ``.name`` or ``.bar``.
- ``p.energy``: ``float`` in ``0.0..1.0``. Defaults to ``0.5`` when no
  ``Section.energy`` or ``comp.energy(...)`` is configured.

First runs a sectionless composition to verify ``p.section is None`` and
``p.energy == 0.5``, then renders a 16-bar 2-section ``Form`` (``"low"`` energy
``0.25``, ``"high"`` energy ``0.95``) that switches pitch register by
``p.section.name`` and scales note count from ``p.energy``.

Renders 16 bars to ``04_section_energy.mid``.
"""

import pathlib
import typing

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1


def run_sectionless_check () -> None:

	"""Confirm defaults when no form or energy map is configured."""

	seen: typing.List[typing.Tuple[typing.Optional[str], float]] = []
	comp = subsequence.Composition(bpm=120, key="A", scale="minor", seed=1)

	@comp.pattern(channel=1, bars=1)
	def probe (p: subsequence.PatternBuilder) -> None:

		"""Record section and energy defaults."""

		sec_name = p.section.name if p.section is not None else None
		seen.append((sec_name, p.energy))
		p.note(60, beat=0.0, duration=1.0, velocity=80)

	comp.render(bars=2, filename=None, split_channels=False)
	assert seen[:2] == [(None, 0.5), (None, 0.5)], f"unexpected sectionless state: {seen}"
	assert all(entry == (None, 0.5) for entry in seen)
	print("sectionless check:", seen[:2])


form_log: typing.List[typing.Tuple[int, typing.Optional[str], float, int]] = []

composition = subsequence.Composition(bpm=118, key="A", scale="minor", seed=42)
composition.form([
	subsequence.Section("low", bars=8, energy=0.25),
	subsequence.Section("high", bars=8, energy=0.95),
])


@composition.pattern(channel=LEAD_CHANNEL, bars=1)
def adaptive_lead (p: subsequence.PatternBuilder) -> None:

	"""Switch register by section name and scale note count from p.energy."""

	if p.section is not None:
		section_name: typing.Optional[str] = p.section.name
		base_pitch = 57 if section_name == "low" else 72
	else:
		section_name = None
		base_pitch = 64

	note_count = max(1, round(p.energy * 8))
	spacing = 4.0 / note_count
	scale_offsets = [0, 2, 3, 5, 7, 8, 10, 12]

	for i in range(note_count):
		pitch = base_pitch + scale_offsets[i % len(scale_offsets)]
		velocity = int(60 + p.energy * 50)
		p.note(pitch, beat=i * spacing, duration=spacing * 0.8, velocity=velocity)

	form_log.append((p.bar, section_name, p.energy, note_count))


if __name__ == "__main__":

	run_sectionless_check()
	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)

	low_bars = [entry for entry in form_log if entry[1] == "low"]
	high_bars = [entry for entry in form_log if entry[1] == "high"]

	assert len(low_bars) == 8 and len(high_bars) == 8
	assert all(e == 0.25 for _, _, e, _ in low_bars)
	assert all(e == 0.95 for _, _, e, _ in high_bars)
	assert high_bars[0][3] > low_bars[0][3]

	print(f"low  section sample: {low_bars[0]}")
	print(f"high section sample: {high_bars[0]}")
