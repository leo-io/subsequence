"""Didactic example 01 - Chord: root pitch class plus quality.

Focuses exclusively on ``subsequence.Chord`` and every one of its
construction parameters and query methods:

- ``root_pc``: Pitch class ``0..11`` (``0`` = C, ``7`` = G). A pitch class has no
  octave - the register is chosen only when the chord is realised.
- ``quality``: Name of the interval collection. Built-ins are ``major``, ``minor``,
  ``diminished``, ``augmented``, ``dominant_7th``, ``major_7th``, ``minor_7th``,
  ``half_diminished_7th``, ``diminished_7th``, ``sus2`` and ``sus4``.
- ``.intervals()``: Semitone offsets from the root, equal to the entry in
  ``subsequence.chords.CHORD_INTERVALS``.
- ``.name()``: Human-readable symbol such as ``Cm7``.
- ``.root_note(60)``: The chord root nearest to MIDI note 60.
- ``.bass_note(60, octave_offset=-1)``: That root shifted by whole octaves.
- ``.tones(root=60, inversion=0, count=None)``: Realised MIDI pitches. A ``count``
  larger than the chord stacks the tones again an octave higher.

The comparison keeps the root pitch (60), voice count, rhythm and seed fixed
while the render walks through four 4-bar passes:

1. ``Chord(0, "major")`` - the major triad.
2. ``Chord(0, "minor_7th")`` - same root, different quality.
3. ``Chord(7, "minor_7th")`` - same quality moved to a second root.
4. ``Chord(0, "major")`` with ``count=6`` - octave-stacked wrap beyond the triad.

Every chord sits one octave above a ``bass_note`` pedal on a second channel.

Renders 16 bars to ``01_chord.mid``.
"""

import pathlib

import subsequence
import subsequence.chords

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
BASS_CHANNEL = 2
ROOT = 60

C_MAJOR = subsequence.Chord(0, "major")
C_MINOR_7 = subsequence.Chord(0, "minor_7th")
G_MINOR_7 = subsequence.Chord(7, "minor_7th")

# Contract checks - quality tables, naming and realised pitches.
for chord in (C_MAJOR, C_MINOR_7, G_MINOR_7):
	assert chord.intervals() == subsequence.chords.CHORD_INTERVALS[chord.quality]

assert C_MAJOR.intervals() == [0, 4, 7]
assert C_MINOR_7.intervals() == [0, 3, 7, 10]
assert C_MAJOR.name() == "C"
assert C_MINOR_7.name() == "Cm7"
assert G_MINOR_7.name() == "Gm7"

# Pitch-class identity versus realised pitch: the same quality on a new root
# keeps its intervals, and every realised pitch stays congruent with root_pc.
assert G_MINOR_7.intervals() == C_MINOR_7.intervals()
assert C_MINOR_7.root_note(ROOT) == 60
assert G_MINOR_7.root_note(ROOT) == 55
assert G_MINOR_7.root_note(ROOT) % 12 == G_MINOR_7.root_pc
assert G_MINOR_7.bass_note(ROOT, octave_offset=-1) == 43

assert C_MINOR_7.bass_note(ROOT, octave_offset=-1) == 48
assert C_MINOR_7.tones(root=ROOT, inversion=0, count=None) == [60, 63, 67, 70]
assert all(pitch % 12 == (G_MINOR_7.root_pc + offset) % 12 for pitch, offset in zip(G_MINOR_7.tones(root=ROOT), G_MINOR_7.intervals()))

# count larger than the chord wraps by stacking the tones an octave higher.
assert C_MAJOR.tones(root=ROOT, count=6) == [60, 64, 67, 72, 76, 79]
assert len(C_MAJOR.tones(root=ROOT, count=2)) == 2

composition = subsequence.Composition(bpm=92, key="C", scale="ionian", seed=1)


@composition.pattern(channel=CHORD_CHANNEL, bars=4)
def chords (p: subsequence.PatternBuilder) -> None:

	"""Play one chord per 4-bar pass, re-struck each bar, at a fixed root of 60."""

	phase = p.cycle % 4
	chord = (C_MAJOR, C_MINOR_7, G_MINOR_7, C_MAJOR)[phase]
	count = 6 if phase == 3 else None

	for bar in range(4):
		p.chord(chord, root=ROOT, velocity=84, duration=3.5, count=count, beat=bar * 4.0)


@composition.pattern(channel=BASS_CHANNEL, bars=4)
def bass (p: subsequence.PatternBuilder) -> None:

	"""Hold the chord's own bass_note one octave below the chord root."""

	phase = p.cycle % 4
	chord = (C_MAJOR, C_MINOR_7, G_MINOR_7, C_MAJOR)[phase]

	for bar in range(4):
		p.note(chord.bass_note(ROOT, octave_offset=-1), beat=bar * 4.0, velocity=96, duration=3.5)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
