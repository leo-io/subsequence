"""Didactic example 09 - p.phrase window placement and alignment.

Focuses on ``PatternBuilder.phrase()`` and every parameter:

- ``value``: A 16-beat (4-bar) ``Phrase`` placed through a 4-beat (1-bar)
  pattern window across 16 bars.
- ``root``: Register anchor for degree resolution (default ``60``).
- ``velocity``: Optional velocity override applied to every note.
- ``fit``: Harmonic fit strength passed through to ``motif()``.
- ``resolution``: Control-ramp pulse density passed through to ``motif()``.
- ``align``: ``"pattern"`` (default, ``pos = (p.cycle * len + offset) % phrase.length``)
  or ``"section"`` (restarts on form section entry; raises ``ValueError`` when
  no ``composition.form(...)`` is defined).
- ``offset``: Beats added to the computed position (phase shift).

Renders 16 bars to ``09_p_phrase.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

PATTERN_ALIGN_CHANNEL = 1
SECTION_ALIGN_CHANNEL = 2
OFFSET_CHANNEL = 3

# 16-beat (4-bar) phrase to walk across 4-beat pattern windows.
long_phrase = subsequence.Phrase([
	subsequence.motif([1, 2, 3, 5], length=4.0),
	subsequence.motif([6, 5, 3, 2], length=4.0),
	subsequence.motif([4, 3, 2, 1], length=4.0),
	subsequence.motif([5, 4, 2, 1], length=4.0),
])
assert long_phrase.length == 16.0

# Confirm align="section" raises ValueError when no form is defined.
no_form_comp = subsequence.Composition(bpm=112, key="C", scale="major", seed=1)
saw_missing_form_error = False


@no_form_comp.pattern(channel=1, beats=4)
def _needs_form (p: subsequence.PatternBuilder) -> None:

	"""Helper pattern to verify missing-form ValueError."""

	global saw_missing_form_error
	try:
		p.phrase(long_phrase, align="section")
	except ValueError:
		saw_missing_form_error = True


no_form_comp.render(bars=1, filename=None, split_channels=False)
assert saw_missing_form_error, "Expected ValueError for align='section' without form"

# Main composition with a form: 6-bar intro + 10-bar main so section restart differs from pattern cycle.
composition = subsequence.Composition(bpm=112, key="C", scale="major", seed=42)
composition.harmony(style="functional_major", cycle_beats=4, key_pull=0.3)
composition.form([
	subsequence.Section("intro", bars=6),
	subsequence.Section("main", bars=10),
])


@composition.pattern(channel=PATTERN_ALIGN_CHANNEL, beats=4)
def pattern_align_part (p: subsequence.PatternBuilder) -> None:

	"""Place phrase with align='pattern', explicit root, velocity, fit, and resolution."""

	p.phrase(
		long_phrase,
		root=60,
		velocity=88,
		fit=0.0,
		resolution=16,
		align="pattern",
		offset=0.0,
	)


@composition.pattern(channel=SECTION_ALIGN_CHANNEL, beats=4)
def section_align_part (p: subsequence.PatternBuilder) -> None:

	"""Place phrase with align='section' so it restarts at bar 7 (section 'main')."""

	p.phrase(
		long_phrase,
		root=72,
		velocity=82,
		fit=0.5,
		align="section",
		offset=0.0,
	)


@composition.pattern(channel=OFFSET_CHANNEL, beats=4)
def offset_part (p: subsequence.PatternBuilder) -> None:

	"""Place phrase with align='pattern' and a 2-beat phase shift (offset=2.0)."""

	p.phrase(
		long_phrase,
		root=48,
		velocity=76,
		fit=0.0,
		align="pattern",
		offset=2.0,
	)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
