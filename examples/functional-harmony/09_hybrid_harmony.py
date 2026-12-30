"""Example 09 - hybrid harmony (written opening into live graph walk).

Binds a short 4-bar progression alongside a live ``functional_major`` style
using ``Composition.harmony(progression=..., style=...)``. The engine walks
the written opening span by span and, once exhausted, falls through seamlessly
into live graph traversal on the same harmonic rhythm.

Listen for:
- Bars 1-4: the written opening ``I - vi - IV - V`` in C major.
- Bar 5 onward: the first generated chord selected by ``functional_major``.

Run: ``uv run python examples/functional-harmony/09_hybrid_harmony.py``
Inputs: none.
Expected output: renders 12 bars to ``09_hybrid_harmony.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

composition = subsequence.Composition(bpm=108, key="C", scale="ionian", seed=42)
composition.harmony(
	progression=["I", "vi", "IV", "V"],
	style="functional_major",
	cycle_beats=4,
	dominant_7th=True,
	key_pull=0.7,
)


@composition.pattern(channel=1, beats=4, voice_leading=True)
def pad (p, chord):

	"""Sustained voice-led chords outlining the hybrid progression."""

	p.chord(chord, root=60, count=4, velocity=(66, 82), legato=0.9)


@composition.pattern(channel=2, beats=4)
def bass (p, chord):

	"""Warm bass anchor tracking each chord change."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.5, velocity=(82, 94))


if __name__ == "__main__":

	composition.render(bars=12, filename=OUTPUT_MIDI, split_channels=False)
