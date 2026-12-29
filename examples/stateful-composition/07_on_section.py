"""Didactic example 07 - comp.on_section form-transition callback.

Demonstrates ``composition.on_section(callback)`` resetting a per-section hit
counter on every section entry (and handling ``None`` when a finite
``at_end="stop"`` form ends) over G-major harmony.

Renders 16 bars to ``07_on_section.mid``.
"""

import pathlib
import typing

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
CHORD_CHANNEL = 2

composition = subsequence.Composition(bpm=120, key="G", scale="major", seed=42)
composition.data["hits_in_section"] = 0
composition.form([
	subsequence.Section("intro", bars=4),
	subsequence.Section("verse", bars=8),
	subsequence.Section("outro", bars=4),
], at_end="stop")
composition.harmony(style="functional_major", cycle_beats=4, key_pull=0.3)


def handle_section (info: typing.Optional[subsequence.form_state.SectionInfo]) -> None:

	"""Reset the per-section counter cleanly on every transition."""

	_ = info
	composition.data["hits_in_section"] = 0


composition.on_section(handle_section)


@composition.pattern(channel=LEAD_CHANNEL, bars=1)
def pulse (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Step upward across chord tones based on the reset section counter."""

	hit = p.data["hits_in_section"]
	p.data["hits_in_section"] = hit + 1
	root = 71 if (p.section is not None and p.section.name == "verse") else 67
	tones = chord.tones(root=root, count=4)
	p.note(tones[hit % len(tones)], beat=0.0, duration=0.9, velocity=(74, 90))


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain gentle G-major chords beneath the section-reset lead."""

	p.chord(chord, root=48, count=3, velocity=(48, 60), legato=0.92)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
