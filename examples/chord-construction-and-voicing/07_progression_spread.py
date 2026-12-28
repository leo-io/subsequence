"""Didactic example 07 - Progression.spread: close, open and wide voicings.

Focuses exclusively on ``Progression.spread(style)``:

- ``style``: ``"close"`` (tones stacked as a closed chord), ``"open"`` (drop-2:
  the second voice from the top drops an octave) or ``"wide"`` (drop-2-and-4: the
  second and fourth voices from the top drop an octave). Any other value is
  refused.

The progression is four 4-voice seventh chords ``Cmaj7, Am7, Fmaj7, G7`` at four
beats each, held at ``root=60`` and ``inversion=0`` so only the spread changes.
The render plays the three styles for four bars each, then ``close`` again.

Assertions confirm, for every chord:

- The ordered pitch span ``max - min`` grows strictly from close to open to wide.
- Spreading never changes the pitch-class set - only register distribution.
- The valid style set is exactly ``{"close", "open", "wide"}``.

Renders 16 bars to ``07_progression_spread.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
ROOT = 60

BASE = subsequence.progression(["Cmaj7", "Am7", "Fmaj7", "G7"], beats=4)

STYLES = ["close", "open", "wide"]
SPREADS = {style: BASE.spread(style) for style in STYLES}

for index in range(len(BASE.spans)):
	voicings = {style: SPREADS[style].spans[index].tones(ROOT) for style in STYLES}
	extents = {style: max(pitches) - min(pitches) for style, pitches in voicings.items()}

	assert all(len(pitches) == 4 for pitches in voicings.values())
	assert extents["close"] < extents["open"] < extents["wide"]
	assert {p % 12 for p in voicings["close"]} == {p % 12 for p in voicings["open"]} == {p % 12 for p in voicings["wide"]}
	assert voicings["close"] == sorted(voicings["close"])

# Only three styles exist.
for bad_style in ("drop3", "spread", ""):
	try:
		BASE.spread(bad_style)
	except ValueError:
		pass
	else:
		raise AssertionError(bad_style)

# The source progression keeps its default close voicing (stored as None).
assert all(span.spread is None for span in BASE.spans)

PLAN = ["close", "open", "wide", "close"]

composition = subsequence.Composition(bpm=84, key="C", scale="ionian", seed=7)


@composition.pattern(channel=CHORD_CHANNEL, bars=4)
def spread (p: subsequence.PatternBuilder) -> None:

	"""Play one spread style per 4-bar pass as block chords."""

	variant = SPREADS[PLAN[p.cycle % len(PLAN)]]

	for chord, start, length in p.progression(variant, harmonic_rhythm=4):
		p.chord(chord, root=ROOT, velocity=84, duration=length - 0.25, beat=start)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
