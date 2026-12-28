"""Didactic example 02 - sentence classical phrase form.

Focuses on ``subsequence.sentence()`` and every parameter:

- ``motif``: The basic idea (degree content; the cadential close re-aims the
  final pitched degree).
- ``bars``: Total sentence length in bars (must divide evenly across 4 units:
  idea, idea, continuation, cadential close).
- ``cadence``: Close formula name - ``"open"`` lands on degree ``5``,
  ``"strong"`` lands on degree ``1``.
- ``seed``: Fixes the generated continuation and cadential units.
- ``beats_per_bar``: Bar size in beats (``4.0`` by default).

Verifies final pitched degree matches ``cadence_formula(cadence).close_degree``
and places phrases with ``fit=0.0`` so exact melodic closure is heard.

Renders 16 bars to ``02_sentence.mid``.
"""

import pathlib

import subsequence
from subsequence.cadences import cadence_formula

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

OPEN_CHANNEL = 1
STRONG_CHANNEL = 2

idea = subsequence.motif([5, 6, 5, 3, None, 1, 2, 3], beats=[0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5], length=4.0)
assert idea.length == 4.0

# 4-bar sentences: open (close degree 5) vs strong (close degree 1).
sent_open_4 = subsequence.sentence(idea, bars=4, cadence="open", seed=11, beats_per_bar=4.0)
sent_strong_4 = subsequence.sentence(idea, bars=4, cadence="strong", seed=11, beats_per_bar=4.0)

# 8-bar sentences: same idea tiled to 2 bars per unit.
sent_open_8 = subsequence.sentence(idea, bars=8, cadence="open", seed=11, beats_per_bar=4.0)
sent_strong_8 = subsequence.sentence(idea, bars=8, cadence="strong", seed=11, beats_per_bar=4.0)

for ph, bars, cad in [
	(sent_open_4, 4, "open"),
	(sent_strong_4, 4, "strong"),
	(sent_open_8, 8, "open"),
	(sent_strong_8, 8, "strong"),
]:
	assert len(ph.segments) == 4
	assert ph.length == bars * 4.0
	assert ph.segments[0] == ph.segments[1]
	pitched = [e.pitch for e in ph.segments[-1].events if e.pitch is not None]
	last_degree = pitched[-1].step if isinstance(pitched[-1], subsequence.Degree) else pitched[-1]
	assert last_degree == cadence_formula(cad).close_degree

composition = subsequence.Composition(bpm=112, key="G", scale="major", seed=42)
composition.harmony(style="functional_major", cycle_beats=4, key_pull=0.2)


@composition.pattern(channel=OPEN_CHANNEL, beats=4)
def open_sentence_part (p: subsequence.PatternBuilder) -> None:

	"""Play the 4-bar open sentence in bars 1-8 and the 8-bar open sentence in bars 9-16."""

	if p.cycle < 8:
		p.phrase(sent_open_4, root=67, fit=0.0)
	else:
		p.phrase(sent_open_8, root=67, fit=0.0)


@composition.pattern(channel=STRONG_CHANNEL, beats=4)
def strong_sentence_part (p: subsequence.PatternBuilder) -> None:

	"""Play the 4-bar strong sentence in bars 1-8 and the 8-bar strong sentence in bars 9-16."""

	if p.cycle < 8:
		p.phrase(sent_strong_4, root=55, fit=0.0)
	else:
		p.phrase(sent_strong_8, root=55, fit=0.0)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
