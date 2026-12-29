"""Didactic example 07 - Progression.spread: close, open and wide voicings.

Demonstrates ``Progression.spread(style)`` across the three valid spread
styles without altering pitch-class content:

- ``"close"``: Stacked closed voicing.
- ``"open"``: Drop-2 voicing (second voice from top dropped an octave).
- ``"wide"``: Drop-2-and-4 voicing (second and fourth voices from top dropped).

Four sections step from close to open to wide and back to close, using each
resolved ``ChordSpan.tones(root)`` so the growing vertical extent is heard
directly alongside a subtle upper melody.

Renders 16 bars to ``07_progression_spread.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
BASS_CHANNEL = 2
LEAD_CHANNEL = 3

BASE = subsequence.progression(["Cmaj7", "Am7", "Fmaj7", "G7"], beats=4)
SPREADS = {
	"close": BASE.spread("close"),
	"open": BASE.spread("open"),
	"wide": BASE.spread("wide"),
}

composition = subsequence.Composition(bpm=84, key="C", scale="ionian", seed=7)
composition.form([
	subsequence.Section("close", bars=4),
	subsequence.Section("open", bars=4),
	subsequence.Section("wide", bars=4),
	subsequence.Section("return_close", bars=4),
], loop=True)
composition.harmony(progression=BASE, cycle_beats=4)


@composition.pattern(channel=CHORD_CHANNEL, beats=4)
def spread_chords (p: subsequence.PatternBuilder) -> None:

	"""Play each section's spread voicing via ChordSpan.tones()."""

	name = p.section.name if p.section is not None else "close"
	prog = SPREADS["close" if name == "return_close" else name]
	span = prog.spans[p.cycle % len(prog.spans)]
	p.strum(span.tones(60), velocity=(66, 84), spacing=0.04, direction="low_to_high", legato=0.9)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Support each spread voicing with a gentle root bass."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, velocity=(82, 92), duration=3.3)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def inner_echo (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Echo the top chord tones across the bar."""

	if p.cycle % 2 == 1:
		p.arpeggio(chord, root=72, count=3, beat=1.5, span=2.0, spacing=0.5, velocity=(52, 68), direction="high_to_low")


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
