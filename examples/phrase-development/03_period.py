"""Didactic example 03 - period antecedent-consequent phrase form.

Focuses on ``subsequence.period()`` and every parameter:

- ``antecedent``: Either a single ``Motif`` or a multi-bar ``Phrase`` whose
  segmentation is preserved.
- ``cadence``: Consequent close formula - ``"open"`` lands on degree ``5``,
  ``"strong"`` lands on degree ``1``.
- ``beats_per_bar``: Bar size in beats recorded for ``reroll()`` windows.

Verifies that consequent length equals antecedent length
(``total == 2 * antecedent.length``) and compares ``cadence="open"`` against
``cadence="strong"`` for both a 2-bar ``Motif`` and a multi-bar ``Phrase``.

Renders 16 bars to ``03_period.mid``.
"""

import pathlib

import subsequence
from subsequence.cadences import cadence_formula

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

MOTIF_PERIOD_CHANNEL = 1
PHRASE_PERIOD_CHANNEL = 2

# (1) Single 2-bar (8-beat) Motif antecedent.
motif_ant = subsequence.motif([3, 4, 5, 1, None, 6, 5, 4], length=8.0)
p_motif_open = subsequence.period(motif_ant, cadence="open", beats_per_bar=4.0)
p_motif_strong = subsequence.period(motif_ant, cadence="strong", beats_per_bar=4.0)

assert p_motif_open.length == 2 * motif_ant.length == 16.0
assert p_motif_strong.length == 2 * motif_ant.length == 16.0
assert len(p_motif_strong.segments) == 2

# (2) Multi-bar Phrase antecedent (two 1-bar segments = 8 beats).
seg_1 = subsequence.motif([1, 2, 3, 5], length=4.0)
seg_2 = subsequence.motif([4, 3, 2, 3], length=4.0)
phrase_ant = subsequence.Phrase([seg_1, seg_2])
p_phrase_open = subsequence.period(phrase_ant, cadence="open", beats_per_bar=4.0)
p_phrase_strong = subsequence.period(phrase_ant, cadence="strong", beats_per_bar=4.0)

assert p_phrase_open.length == 2 * phrase_ant.length == 16.0
assert p_phrase_strong.length == 2 * phrase_ant.length == 16.0
assert len(p_phrase_strong.segments) == 4


def _last_degree (ph: subsequence.Phrase) -> int:

	"""Return the final pitched scale degree number in a Phrase."""

	pitched = [e.pitch for e in ph.segments[-1].events if e.pitch is not None]
	last = pitched[-1]
	return int(last.step if isinstance(last, subsequence.Degree) else last)


assert _last_degree(p_motif_open) == cadence_formula("open").close_degree
assert _last_degree(p_motif_strong) == cadence_formula("strong").close_degree
assert _last_degree(p_phrase_open) == cadence_formula("open").close_degree
assert _last_degree(p_phrase_strong) == cadence_formula("strong").close_degree

composition = subsequence.Composition(bpm=108, key="F", scale="major", seed=42)
composition.harmony(style="functional_major", cycle_beats=4, key_pull=0.25)


@composition.pattern(channel=MOTIF_PERIOD_CHANNEL, beats=4)
def motif_period_part (p: subsequence.PatternBuilder) -> None:

	"""Play the Motif-based period (open in bars 1-8, strong in bars 9-16)."""

	if p.cycle < 8:
		p.phrase(p_motif_open, root=65, fit=0.0)
	else:
		p.phrase(p_motif_strong, root=65, fit=0.0)


@composition.pattern(channel=PHRASE_PERIOD_CHANNEL, beats=4)
def phrase_period_part (p: subsequence.PatternBuilder) -> None:

	"""Play the Phrase-based period (open in bars 1-8, strong in bars 9-16)."""

	if p.cycle < 8:
		p.phrase(p_phrase_open, root=53, fit=0.0)
	else:
		p.phrase(p_phrase_strong, root=53, fit=0.0)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
