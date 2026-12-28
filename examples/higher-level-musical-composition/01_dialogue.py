"""Higher-level musical composition example 01 - thematic dialogue.

Support: **Partial**. Subsequence supplies individual combinators
(``Motif.answer``, ``Phrase.develop``, ``period``, ``comp.section_motifs``),
not a semantic dialogue engine. Placement uses ``fit=0.0`` where exact
destination scale degrees matter.

Parameters demonstrated:

- ``Motif.answer(to=...)``: Re-aims a call motif's tail to an open (``5``)
  or closed (``1``) destination degree.
- ``Phrase.develop(motif, bars, plan, seed, beats_per_bar)``: Grows a 1-bar
  call motif into a 4-bar developed antecedent following ``["a", "a", "b", "c"]``.
- ``period(antecedent, cadence, beats_per_bar)``: Builds an 8-bar classical
  period (question + strong-cadence answer).
- ``comp.section_motifs(section_name, value, part)``: Binds complementary
  fragments to named parts (``"call"``, ``"reply"``) across two 8-bar sections.

Renders 16 bars to ``01_dialogue.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CALL_CHANNEL = 1
REPLY_CHANNEL = 2

composition = subsequence.Composition(bpm=112, key="C", scale="major", seed=11)
composition.harmony(style="functional_major", cycle_beats=4, key_pull=0.45)

composition.form([
	subsequence.Section("exposition", bars=8, energy=0.55),
	subsequence.Section("resolution", bars=8, energy=0.75),
])

# 1-bar degree-based call motif.
call = subsequence.Motif.degrees(
	[1, 3, 5, 4],
	beats=[0.0, 1.0, 2.0, 3.0],
	velocities=[94, 82, 90, 78],
	durations=[0.75, 0.75, 0.75, 0.75],
	length=4.0,
)

# Open and closed answers derived from the call.
open_answer = call.answer(to=5)
closed_answer = call.answer(to=1)

assert open_answer.events[-1].pitch == subsequence.Degree(5)
assert closed_answer.events[-1].pitch == subsequence.Degree(1)

# 4-bar developed antecedent via Phrase.develop.
antecedent = subsequence.Phrase.develop(
	call,
	bars=4,
	plan=["a", "a", "b", "c"],
	seed=11,
	beats_per_bar=4.0,
)
assert antecedent.length == 16.0

# 8-bar period (antecedent + consequent ending on strong cadence).
full_period = subsequence.period(antecedent, cadence="strong", beats_per_bar=4.0)
assert full_period.length == 32.0

# Complementary reply fragments for the two sections.
exposition_reply = subsequence.Phrase([
	subsequence.Motif.empty(),
	open_answer,
	subsequence.Motif.empty(),
	closed_answer,
])
resolution_reply = subsequence.Phrase([
	open_answer,
	subsequence.Motif.empty(),
	open_answer.transpose(steps=1),
	closed_answer,
])

composition.section_motifs("exposition", antecedent, part="call")
composition.section_motifs("exposition", exposition_reply, part="reply")
composition.section_motifs("resolution", full_period, part="call")
composition.section_motifs("resolution", resolution_reply, part="reply")

composition.phrase_part(
	channel=CALL_CHANNEL,
	part="call",
	root=60,
	beats=4,
	velocity=90,
	fit=0.0,
)
composition.phrase_part(
	channel=REPLY_CHANNEL,
	part="reply",
	root=67,
	beats=4,
	velocity=78,
	fit=0.0,
)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
