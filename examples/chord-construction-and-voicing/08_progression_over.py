"""Didactic example 08 - Progression.over: slash chords and pedal bass.

Demonstrates ``Progression.over(bass, only=None)`` for pedals and slash chords:

- Fixed note-name pedal (``over("C")``): key-independent pitch class.
- Key-relative tonic pedal (``over("tonic")``): resolves to the active key.
- Selective slash chords (``over("E", only=[1, 3])``): 1-based slot targets.
- Clearing a bass override (``over(None)``).

Four 4-bar sections bind each variant through ``section_chords``, and the
bass voice reads each span's resolved bass pitch so pedals and slash basses
are clearly heard under the harmony.

Renders 16 bars to ``08_progression_over.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
BASS_CHANNEL = 2

BASE = subsequence.progression([1, 6, 4, 5], beats=4)
VARIANTS = {
	"pedal_c": BASE.over("C"),
	"pedal_tonic_f": BASE.over("tonic"),
	"slash_e": BASE.over("E", only=[1, 3]),
	"cleared": BASE.over("C").over(None),
}

composition = subsequence.Composition(bpm=96, key="C", scale="ionian", seed=8)
composition.form([
	subsequence.Section("pedal_c", bars=4, key="C"),
	subsequence.Section("pedal_tonic_f", bars=4, key="F"),
	subsequence.Section("slash_e", bars=4, key="C"),
	subsequence.Section("cleared", bars=4, key="C"),
], loop=True)
composition.harmony(cycle_beats=4)
for name, variant in VARIANTS.items():
	composition.section_chords(name, variant)


@composition.pattern(channel=CHORD_CHANNEL, beats=4, voice_leading=True)
def upper_chords (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Voice the upper harmony smoothly above the pedal or slash bass."""

	p.strum(chord, root=60, count=4, spacing=0.04, direction="low_to_high", velocity=(66, 82), legato=0.88)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def slash_bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sound the span's pedal/slash bass when present, else the chord root."""

	section_name = p.section.name if p.section is not None else "pedal_c"
	key = p.section.key if p.section is not None and p.section.key is not None else "C"
	resolved = VARIANTS[section_name].resolve(key=key)
	span = resolved.spans[p.cycle % len(resolved.spans)]

	if isinstance(span.bass, int):
		bass_pitch = 36 + (span.bass % 12)
	else:
		bass_pitch = chord.bass_note(48, octave_offset=-1)

	p.note(bass_pitch, beat=0.0, velocity=(88, 98), duration=2.8)
	if p.cycle % 2 == 1:
		p.note(bass_pitch + 12, beat=3.0, velocity=(64, 74), duration=0.75)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
