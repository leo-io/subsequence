"""Didactic example 05 - comp.energy ramps and min_energy gating.

Focuses on ``Composition.energy()`` and ``Composition.pattern(..., min_energy=...)``:

- ``energies``: Mapping of ``section_name`` to either a fixed ``float`` or a
  ``(start, end)`` tuple that linearly ramps ``p.energy`` across the section.
  Overrides any ``Section.energy`` payload and replaces the entire dict on
  re-call.
- ``min_energy``: Automatic gating threshold on ``@composition.pattern()``.
  A pattern plays only when ``p.energy >= min_energy`` (default ``p.energy``
  is ``0.5`` when no energy config is set).

Registers three patterns at ``min_energy=0.2``, ``0.5``, and ``0.9`` across a
3-section form (``intro`` 4, ``build`` 4, ``drop`` 8) with
``{"intro": 0.25, "build": (0.2, 1.0), "drop": 0.9}``.

Renders 16 bars to ``05_comp_energy.mid``.
"""

import pathlib
import typing

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

BED_CHANNEL = 1
PULSE_CHANNEL = 2
LEAD_CHANNEL = 3

composition = subsequence.Composition(bpm=124, key="F", scale="minor", seed=33)
composition.form([
	subsequence.Section("intro", 4, energy=0.9),
	subsequence.Section("build", 4, energy=0.1),
	subsequence.Section("drop", 8, energy=0.2),
])

# comp.energy() overrides Section.energy payloads.
composition.energy({
	"intro": 0.25,
	"build": (0.2, 1.0),
	"drop": 0.9,
})

composition.section_chords("intro", ["i", "VI"])
composition.section_chords("build", ["iv", "V"])
composition.section_chords("drop", ["i", "VI", "III", "VII"])

fired: typing.Dict[str, typing.List[int]] = {
	"bed": [],
	"pulse": [],
	"lead": [],
}


@composition.pattern(channel=BED_CHANNEL, beats=4, min_energy=0.2)
def bed (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Active throughout intro (0.25 >= 0.2), build ramp, and drop (0.9 >= 0.2)."""

	fired["bed"].append(p.cycle)
	p.chord(chord, root=48, velocity=62, duration=3.8)


@composition.pattern(channel=PULSE_CHANNEL, beats=4, min_energy=0.5)
def pulse (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Enters mid-ramp during build and stays on for drop."""

	fired["pulse"].append(p.cycle)
	bass_note = chord.tones(root=48, count=1)[0]
	for beat in (0.0, 1.0, 2.0, 3.0):
		p.note(bass_note, beat=beat, velocity=82, duration=0.45)


@composition.pattern(channel=LEAD_CHANNEL, beats=4, min_energy=0.9)
def lead (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Enters at the exact 0.9 boundary on drop."""

	fired["lead"].append(p.cycle)
	tones = chord.tones(root=60, count=4)
	for idx, beat in enumerate((0.0, 1.0, 2.0, 3.0)):
		p.note(tones[idx % len(tones)], beat=beat, velocity=96, duration=0.65)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
	# All 16 bars have energy >= 0.2.
	assert all(bar in fired["bed"] for bar in range(16))
	# Build ramp crosses 0.5 mid-section; drop is all active.
	assert 0 not in fired["pulse"]
	assert any(4 <= bar < 8 for bar in fired["pulse"])
	assert all(bar in fired["pulse"] for bar in range(8, 16))
	# Drop hits exact 0.9 boundary.
	assert all(bar in fired["lead"] for bar in range(8, 16))
	print("fired counts:", {name: len(bars) for name, bars in fired.items()})
