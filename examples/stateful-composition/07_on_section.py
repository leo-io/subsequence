"""Didactic example 07 - comp.on_section form-transition callback.

Demonstrates ``composition.on_section(callback)`` reading the
``SectionInfo`` payload on every section entry (resetting a per-section hit
counter and updating the active register) and handling ``None`` when a finite
``at_end="stop"`` form ends over G-major harmony.

Run: ``uv run python examples/stateful-composition/07_on_section.py``
Inputs: none.
Expected output: renders 16 bars to ``07_on_section.mid``.
"""

import pathlib
import typing

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
CHORD_CHANNEL = 2

composition = subsequence.Composition(bpm=120, key="G", scale="major", seed=42)
composition.data["hits_in_section"] = 0
composition.data["section_root"] = 67
composition.data["form_finished"] = False
composition.form([
	subsequence.Section("intro", bars=4),
	subsequence.Section("verse", bars=8),
	subsequence.Section("outro", bars=4),
], at_end="stop")
composition.harmony(style="functional_major", cycle_beats=4, key_pull=0.3)


def handle_section (info: typing.Optional[subsequence.form_state.SectionInfo]) -> None:

	"""Reset the counter and shift register on entry; mark completion on None."""

	if info is None:
		composition.data["form_finished"] = True
		return
	composition.data["hits_in_section"] = 0
	composition.data["section_root"] = 71 if info.name == "verse" else 67
	composition.data["form_finished"] = False


composition.on_section(handle_section)


@composition.pattern(channel=LEAD_CHANNEL, bars=1)
def pulse (p, chord):

	"""Step upward across chord tones until the finite form reports None."""

	if p.data["form_finished"]:
		return
	hit = p.data["hits_in_section"]
	p.data["hits_in_section"] = hit + 1
	tones = chord.tones(root=p.data["section_root"], count=4)
	p.note(tones[hit % len(tones)], beat=0.0, duration=0.9, velocity=(74, 90))


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p, chord):

	"""Sustain gentle G-major chords beneath the section-reset lead."""

	p.chord(chord, root=48, count=3, velocity=(48, 60), legato=0.92)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
