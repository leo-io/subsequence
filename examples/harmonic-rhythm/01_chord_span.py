"""Didactic example 01 - ChordSpan immutable voicing decorations.

Demonstrates layering immutable ``subsequence.ChordSpan`` decorations one step
at a time: bare triad, added ``extensions=(7,)``, slash ``bass="E"`` resolved
via ``.resolve(key_pc=0)``, ``inversion=1``, and ``spread="open"``.

Each bar voices the next stage in sequence over a bass anchor and soft top
arpeggio so every decoration layer is heard distinctly.

Renders 16 bars to ``01_chord_span.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
BASS_CHANNEL = 2
ARP_CHANNEL = 3

bare = subsequence.ChordSpan(subsequence.parse_chord("C"), beats=4.0)
with_seventh = subsequence.ChordSpan(bare.chord, beats=bare.beats, extensions=(7,))
with_bass = subsequence.ChordSpan(
	with_seventh.chord,
	beats=with_seventh.beats,
	extensions=with_seventh.extensions,
	bass="E",
).resolve(key_pc=0)
with_inversion = subsequence.ChordSpan(
	with_bass.chord,
	beats=with_bass.beats,
	extensions=with_bass.extensions,
	bass=with_bass.bass,
	inversion=1,
)
with_spread = subsequence.ChordSpan(
	with_inversion.chord,
	beats=with_inversion.beats,
	extensions=with_inversion.extensions,
	bass=with_inversion.bass,
	inversion=with_inversion.inversion,
	spread="open",
)

STAGES = [bare, with_seventh, with_bass, with_inversion, with_spread]

composition = subsequence.Composition(bpm=100, key="C", scale="ionian", seed=10)


@composition.pattern(channel=CHORD_CHANNEL, beats=4)
def chord_span_demo (p: subsequence.PatternBuilder) -> None:

	"""Cycle through each ChordSpan decoration layer with strummed warmth."""

	span = STAGES[p.cycle % len(STAGES)]
	p.strum(span.tones(root=60), velocity=(68, 86), spacing=0.05, direction="low_to_high", legato=0.9)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def span_bass (p: subsequence.PatternBuilder) -> None:

	"""Sound the span's resolved bass note when set, else its root."""

	span = STAGES[p.cycle % len(STAGES)]
	low = 36 + span.bass if isinstance(span.bass, int) else span.chord.bass_note(48, octave_offset=-1)
	p.note(low, beat=0.0, duration=3.2, velocity=(84, 96))


@composition.pattern(channel=ARP_CHANNEL, beats=4)
def halo (p: subsequence.PatternBuilder) -> None:

	"""Trace the decorated span's tones in an upper arpeggio."""

	span = STAGES[p.cycle % len(STAGES)]
	tones = [pitch + 12 for pitch in span.tones(root=60)]
	p.arpeggio(tones, beat=1.0, span=2.5, spacing=0.5, velocity=(52, 68), direction="low_to_high_and_back")


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
