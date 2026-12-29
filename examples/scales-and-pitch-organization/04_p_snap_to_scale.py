"""Didactic example 04 - p.snap_to_scale probabilistic scale quantisation.

Demonstrates ``PatternBuilder.snap_to_scale(key, mode, strength, seed, rng)``
pulling a chromatic 12-note figure progressively into a target scale across
four 4-bar sections:

- ``strength=0.0`` (ionian): untouched chromatic line.
- ``strength=0.5`` (ionian): probabilistic partial snap.
- ``strength=1.0`` (ionian): fully diatonic C ionian.
- ``strength=1.0`` (phrygian): fully modal C phrygian.

Renders 16 bars to ``04_p_snap_to_scale.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

SNAP_CHANNEL = 1
BASS_CHANNEL = 2
PAD_CHANNEL = 3

CHROMATIC_LINE = list(range(60, 72))

composition = subsequence.Composition(bpm=108, key="C", scale="ionian", seed=42)
composition.form([
	subsequence.Section("raw_chromatic", bars=4, scale="ionian"),
	subsequence.Section("half_snap", bars=4, scale="ionian"),
	subsequence.Section("full_ionian", bars=4, scale="ionian"),
	subsequence.Section("full_phrygian", bars=4, scale="phrygian"),
], loop=True)
composition.harmony(style="functional_major", cycle_beats=4)


@composition.pattern(channel=SNAP_CHANNEL, beats=4)
def snapped_chromatic (p: subsequence.PatternBuilder) -> None:

	"""Morph a chromatic line into the active scale via p.snap_to_scale()."""

	spacing = 4.0 / len(CHROMATIC_LINE)
	for i, pitch in enumerate(CHROMATIC_LINE):
		p.note(pitch, beat=i * spacing, duration=spacing * 0.85, velocity=(64, 86))

	sec_name = p.section.name if p.section is not None else "raw_chromatic"
	if sec_name == "half_snap":
		p.snap_to_scale(key="C", mode="ionian", strength=0.5)
	elif sec_name == "full_ionian":
		p.snap_to_scale(key="C", mode="ionian", strength=1.0)
	elif sec_name == "full_phrygian":
		p.snap_to_scale(key="C", mode="phrygian", strength=1.0)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Anchor each bar with a gentle tonic or chord bass note."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.3, velocity=(74, 84))


@composition.pattern(channel=PAD_CHANNEL, beats=4, voice_leading=True)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain subtle harmony so snapped resolutions register clearly."""

	p.chord(chord, root=48, count=3, velocity=(46, 58), legato=0.92)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
