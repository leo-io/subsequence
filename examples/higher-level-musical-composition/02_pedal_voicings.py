"""Higher-level musical composition example 02 - pedal voicings and upper structures.

Support: **Partial**. ``borrow()`` only accepts relative diatonic numerals
(concrete chords raise; accidental or secondary numerals warn and remain
unchanged). ``PitchSet.tones()`` ignores ``root`` by design (absolute pitches),
while still slicing by ``inversion`` and ``count`` if supplied.

Parameters demonstrated:

- ``Progression.over(bass, only)``: Places a pedal bass (``"tonic"``) under
  every chord in the progression.
- ``Progression.borrow(slot)``: Borrows the 1-based chord slot from the
  parallel scale (``IV`` -> ``iv`` in C major).
- ``Progression.extend(*exts, only)``: Adds extensions (``7``, ``9``) to
  selected 1-based slots (``only=[1, 4]``).
- ``Progression.spread(style)``: Compares ``"close"``, ``"open"``, and
  ``"wide"`` voicings across the 16-bar form.
- ``PitchSet(pitches)``: Layers an explicit upper-structure sonority
  (``[62, 66, 71, 76]``) above the pedal bass.

Renders 16 bars to ``02_pedal_voicings.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
PEDAL_CHANNEL = 2
UPPER_STRUCTURE_CHANNEL = 3

composition = subsequence.Composition(bpm=96, key="C", scale="major", seed=2)

# Base 4-bar relative progression in C major: I - vi - IV - V.
base_prog = subsequence.progression(["I", "vi", "IV", "V"], beats=4.0)

# Apply pedal bass, modal interchange (slot 3: IV -> iv), and extensions on slots 1 & 4.
decorated = (
	base_prog
	.over("tonic")
	.borrow(3)
	.extend(7, 9, only=[1, 4])
)

prog_close = decorated.spread("close").resolve("C", "major")
prog_open = decorated.spread("open").resolve("C", "major")
prog_wide = decorated.spread("wide").resolve("C", "major")

# Explicit upper-structure PitchSet (D4, F#4, B4, E5) layered over the C pedal.
upper_structure = subsequence.PitchSet([62, 66, 71, 76])
assert upper_structure.tones(root=48) == [62, 66, 71, 76]
assert upper_structure.tones(root=48, inversion=2, count=2) == [71, 76]

composition.form([
	subsequence.Section("close_voicing", bars=4, energy=0.4),
	subsequence.Section("open_voicing", bars=4, energy=0.55),
	subsequence.Section("wide_voicing", bars=4, energy=0.7),
	subsequence.Section("upper_structure", bars=4, energy=0.8),
])

composition.section_chords("close_voicing", prog_close)
composition.section_chords("open_voicing", prog_open)
composition.section_chords("wide_voicing", prog_wide)
composition.section_chords("upper_structure", prog_wide)


@composition.pattern(channel=CHORD_CHANNEL, beats=4)
def chords_part (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Play the current bar's chord span with the active section's voicing spread."""

	section_name = p.section.name if p.section is not None else "close_voicing"
	prog = {
		"close_voicing": prog_close,
		"open_voicing": prog_open,
		"wide_voicing": prog_wide,
		"upper_structure": prog_wide,
	}[section_name]

	span, _, _ = prog.span_at((p.bar % 4) * 4.0)
	tones = span.tones(root=60, count=4)
	for tone in tones:
		p.note(tone, beat=0.0, velocity=76, duration=3.6)


@composition.pattern(channel=PEDAL_CHANNEL, beats=4)
def pedal_bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sound the tonic pedal (C2 = 36) underneath every chord."""

	p.note(36, beat=0.0, velocity=88, duration=3.8)


@composition.pattern(channel=UPPER_STRUCTURE_CHANNEL, beats=4)
def upper_layer (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Introduce the explicit PitchSet upper structure during the final section."""

	if p.section is not None and p.section.name == "upper_structure":
		p.chord(upper_structure, root=60, velocity=72, duration=3.5, beat=0.0)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
