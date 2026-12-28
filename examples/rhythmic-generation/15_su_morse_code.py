"""Didactic example 15 - su.morse_code textual rhythmic durations.

Focuses on ``subsequence.utils.morse_code()`` and its cell-padding contract:

- ``text``: Input string to encode (contrasting ``"ET"`` and ``"A B"``).
- ``dot``: Duration of a dot cell in beats (default ``0.25``; ``dot <= 0``
  raises ``ValueError``).
- ``dash``: Duration of a dash in beats (default ``0.75``; compared with
  ``0.5`` and ``1.0``).
- ``symbol_gap``: Gap between symbols within a letter (default ``0.25``).
- ``letter_gap``: Gap between letters within a word (default ``0.75``).
- ``word_gap``: Gap between words (default ``1.75``).

Cell-padding contract: each dot, dash, or gap occupies
``round(duration / dot)`` cells with ``0.0`` marking rests/sustain cells.
Under default 1:3:1:3:7 timing, ``morse_code("ET")`` returns
``[0.25, 0.0, 0.0, 0.0, 0.75, 0.0, 0.0]``.

Renders 16 bars to ``15_su_morse_code.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

PITCH = 64
SEED = 42

# Verify default 1:3:1:3:7 cell layout contract and dot <= 0 ValueError.
_et = subsequence.sequence_utils.morse_code("ET")
assert _et == [0.25, 0.0, 0.0, 0.0, 0.75, 0.0, 0.0], f"Unexpected ET layout: {_et}"

_ab = subsequence.sequence_utils.morse_code("A B")
assert len(_ab) > len(_et)

try:
	subsequence.sequence_utils.morse_code("E", dot=0.0)
	raise AssertionError("Expected ValueError for dot <= 0")
except ValueError:
	pass

# Precompute variations isolating dash, symbol_gap, letter_gap, and word_gap.
MORSE_DEFAULT = subsequence.sequence_utils.morse_code("ET", dot=0.25, dash=0.75, symbol_gap=0.25, letter_gap=0.75, word_gap=1.75)
MORSE_SHORT_DASH = subsequence.sequence_utils.morse_code("ET", dot=0.25, dash=0.5, symbol_gap=0.25, letter_gap=0.75, word_gap=1.75)
MORSE_LONG_DASH = subsequence.sequence_utils.morse_code("ET", dot=0.25, dash=1.0, symbol_gap=0.25, letter_gap=0.75, word_gap=1.75)
MORSE_WORDS = subsequence.sequence_utils.morse_code("A B", dot=0.25, dash=0.75, symbol_gap=0.25, letter_gap=0.75, word_gap=1.75)

composition = subsequence.Composition(bpm=120, key="C", scale="minor", seed=SEED)


@composition.pattern(channel=1, beats=4)
def morse_study (p: subsequence.PatternBuilder) -> None:

	"""Step through cell-padded Morse arrays at dot=0.25 beat intervals."""

	phase = p.cycle % 4

	if phase == 0:
		cells = MORSE_DEFAULT

	elif phase == 1:
		cells = MORSE_SHORT_DASH

	elif phase == 2:
		cells = MORSE_LONG_DASH

	else:
		cells = MORSE_WORDS

	dot = 0.25
	for i, dur in enumerate(cells):
		beat = i * dot
		if beat >= 4.0:
			break
		if dur > 0.0:
			p.note(PITCH, beat=beat, velocity=96, duration=dur)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
