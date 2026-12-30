"""Example 05 - absolute PitchSet vs relative degree harmony across keys.

Binds the exact same progression (containing a relative scale degree ``5`` and
an absolute ``PitchSet([60, 64, 67, 71])`` voicing for Cmaj7) to two sections
in different keys via ``section_chords()``: C major and F major.

Listen for:
- Bars 1-2 (C major): degree ``5`` resolves to G; ``PitchSet`` plays C-E-G-B.
- Bars 3-4 (F major): degree ``5`` moves to C; ``PitchSet`` stays fixed on C-E-G-B.

Run: ``uv run python examples/modal-interchange-and-tonality/05_absolute_relative_harmony.py``
Inputs: none.
Expected output: renders 4 bars to ``05_absolute_relative_harmony.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

FIXED_VOICING = subsequence.PitchSet([60, 64, 67, 71])
SHARED_MATERIAL = subsequence.progression([5, FIXED_VOICING], beats=4)

composition = subsequence.Composition(bpm=100, key="C", scale="ionian", seed=42)
composition.form([
	subsequence.Section("key_of_c", bars=2, key="C", scale="ionian"),
	subsequence.Section("key_of_f", bars=2, key="F", scale="ionian"),
], loop=True)

composition.section_chords("key_of_c", SHARED_MATERIAL.resolve(key="C", scale="ionian"))
composition.section_chords("key_of_f", SHARED_MATERIAL.resolve(key="F", scale="ionian"))


@composition.pattern(channel=1, beats=4)
def chords (p, chord):

	"""Voice the relative degree and fixed pitch set in each key."""

	p.chord(chord, root=60, count=4, velocity=(70, 86), legato=0.9)


@composition.pattern(channel=2, beats=4)
def bass (p, chord):

	"""Play the lowest sounding tone of each chord."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.5, velocity=(82, 94))


if __name__ == "__main__":

	composition.render(bars=4, filename=OUTPUT_MIDI, split_channels=False)
