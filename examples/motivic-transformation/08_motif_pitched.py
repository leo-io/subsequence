"""Didactic example 08 - Motif.pitched replacing pitch content on one rhythm.

Focuses on ``Motif.pitched()`` and its single parameter:

- ``spec: Union[int, str, Degree, ChordTone, Approach, None]``: Replaces every
  event's pitch with the supplied specification while preserving onset beats,
  durations, velocities, and probabilities.
  - Strings ``"root"``, ``"third"``, ``"fifth"``, ``"seventh"`` resolve as
    ``ChordTone`` values; other strings are treated as drum names.
  - ``int`` sets an absolute MIDI note.
  - ``Degree``, ``ChordTone``, ``Approach``, or ``None`` pass through.

Renders 16 bars to ``08_motif_pitched.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

MOTIF_CHANNEL = 1

composition = subsequence.Composition(bpm=118, key="C", scale="major", seed=42)
composition.harmony(style="functional_major", cycle_beats=4, key_pull=0.3)

timeline = subsequence.Motif.hits(
	"claves",
	beats=[0.0, 0.75, 1.5, 2.0, 3.0, 3.5],
	velocities=[102, 74, 88, 96, 78, 86],
	durations=[0.5, 0.35, 0.4, 0.6, 0.35, 0.4],
	probabilities=[1.0, 0.9, 1.0, 1.0, 0.85, 1.0],
	length=4.0,
)
original_events = timeline.events

as_midi = timeline.pitched(48)
as_degree = timeline.pitched(subsequence.Degree(5))
as_chord_tone = timeline.pitched("third")

assert timeline.events == original_events
assert as_chord_tone.events[0].pitch == subsequence.ChordTone("third")
for variant in (as_midi, as_degree, as_chord_tone):
	assert len(variant.events) == len(timeline.events)
	for src, dst in zip(timeline.events, variant.events):
		assert (src.beat, src.velocity, src.duration, src.probability) == (
			dst.beat,
			dst.velocity,
			dst.duration,
			dst.probability,
		)

variants = [timeline, as_midi, as_degree, as_chord_tone]


@composition.pattern(channel=MOTIF_CHANNEL, beats=4)
def repitched_line (p: subsequence.PatternBuilder) -> None:

	"""Cycle fixed MIDI (48), Degree(5), and ChordTone('third') over one rhythm."""

	variant = variants[p.cycle % len(variants)]
	if p.cycle % 4 == 0:
		# Place the repitched MIDI bass in bar 1 instead of unmapped drum string.
		p.motif(as_midi, fit=0.0)
	else:
		p.motif(variant, root=60, fit=0.0)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
