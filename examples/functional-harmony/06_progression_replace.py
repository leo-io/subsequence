"""Didactic example 06 - Progression.replace localised substitution.

Demonstrates ``Progression.replace(slot, chord)`` returning a new immutable
progression while preserving each span's beat duration. A mixed-rhythm
``[4, 2, 2, 4]`` template contrasts against a version substituting slot 2
with ``"Eb"`` and slot 4 with ``"V7"``.

Rendered with ``p.progression()`` so the uneven harmonic rhythm is heard
directly alongside a bass line and gentle upper pulse.

Renders 16 bars to ``06_progression_replace.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
BASS_CHANNEL = 2
ARP_CHANNEL = 3

ORIGINAL = subsequence.progression(["I", "vi", "IV", "V"], beats=4.0).with_rhythm([4, 2, 2, 4])
SUBSTITUTED = ORIGINAL.replace(2, "Eb").replace(4, "V7")

composition = subsequence.Composition(bpm=108, key="C", scale="ionian", seed=42)
composition.form([
	subsequence.Section("original", bars=8),
	subsequence.Section("substituted", bars=8),
], loop=True)
composition.harmony(progression=ORIGINAL, cycle_beats=4)


@composition.pattern(channel=CHORD_CHANNEL, bars=3, voice_leading=True)
def chords (p: subsequence.PatternBuilder) -> None:

	"""Play the mixed-rhythm 12-beat progression via Progression.events()."""

	in_sub = p.section is not None and p.section.name == "substituted"
	prog = (SUBSTITUTED if in_sub else ORIGINAL).resolve(key="C", scale="ionian")
	for event in prog.events():
		p.strum(event.chord, root=60, count=4, beat=event.start, spacing=0.04, direction="low_to_high", velocity=(68, 86), duration=event.length - 0.15)


@composition.pattern(channel=BASS_CHANNEL, bars=3)
def bass (p: subsequence.PatternBuilder) -> None:

	"""Track each substituted span's root and duration accurately."""

	in_sub = p.section is not None and p.section.name == "substituted"
	prog = (SUBSTITUTED if in_sub else ORIGINAL).resolve(key="C", scale="ionian")
	for event in prog.events():
		p.note(event.chord.bass_note(48, octave_offset=-1), beat=event.start, velocity=(86, 98), duration=max(0.5, event.length - 0.3))


@composition.pattern(channel=ARP_CHANNEL, bars=3)
def shimmer (p: subsequence.PatternBuilder) -> None:

	"""Echo the substituted colours in a higher register."""

	in_sub = p.section is not None and p.section.name == "substituted"
	prog = (SUBSTITUTED if in_sub else ORIGINAL).resolve(key="C", scale="ionian")
	for event in prog.events():
		if event.length >= 2.0 and p.rng.random() < 0.85:
			p.arpeggio(event.chord, root=72, count=3, beat=event.start + 0.5, span=event.length - 0.75, spacing=0.5, velocity=(54, 72), direction="forward")


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
