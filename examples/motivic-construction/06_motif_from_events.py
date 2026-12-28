"""Didactic example 06 - Motif.from_events, Motif.empty, and MotifEvent.

Focuses exclusively on constructing explicit or empty immutable motifs:

- ``Motif.empty()``: Zero events and ``length == 0.0``. Acts as the identity
  element for closed concatenation ``.then()`` (``empty.then(m) == m`` and
  ``m.then(empty) == m``).
- ``Motif.from_events(events, length=None, controls=())``: Builds a ``Motif``
  from explicit ``MotifEvent`` objects and optional ``ControlEvent`` gestures.
  When ``length=None``, length is inferred to the next whole beat.
- ``MotifEvent(beat, pitch, velocity=100, duration=0.25, probability=1.0,
  origin=None, fit=None)``: Supports simultaneous dyad pitches at the same
  ``beat``, plus optional per-event ``fit`` and ``origin`` metadata.

Renders 16 bars to ``06_motif_from_events.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1

composition = subsequence.Composition(bpm=112, key="C", scale="major", seed=42)
composition.harmony(style="pop_major", cycle_beats=4, key_pull=0.35)

# Explicit MotifEvent list with a simultaneous dyad at beat 0.0 and per-event fit metadata.
events = [
	subsequence.MotifEvent(beat=0.0, pitch=60, velocity=96, duration=1.0, fit=0.0),
	subsequence.MotifEvent(beat=0.0, pitch=64, velocity=92, duration=1.0, fit=0.0),
	subsequence.MotifEvent(beat=1.5, pitch=67, velocity=88, duration=0.75, probability=1.0),
	subsequence.MotifEvent(beat=2.5, pitch=72, velocity=100, duration=0.8, fit=1.0),
]

# Attach one ControlEvent (CC74 filter sweep across 4 beats).
cc_sweep = subsequence.ControlEvent(
	beat=0.0,
	signal=subsequence.motifs.CC(74),
	start=24,
	end=110,
	span=4.0,
	shape="linear",
)

# Inferred length=None rounds up to the next whole beat.
m_inferred = subsequence.Motif.from_events(events=events, length=None, controls=(cc_sweep,))
# Explicit length=6.0 preserves trailing silence.
m_explicit = subsequence.Motif.from_events(events=events, length=6.0, controls=(cc_sweep,))

assert m_inferred.length == 4.0
assert m_explicit.length == 6.0
assert len(m_inferred.events) == 4
assert m_inferred.events[0].fit == 0.0
assert m_inferred.events[3].fit == 1.0
assert len(m_inferred.controls) == 1

# Motif.empty() identity for closed concatenation (.then()).
empty = subsequence.Motif.empty()
assert len(empty.events) == 0
assert empty.length == 0.0
assert empty.then(m_explicit) == m_explicit
assert m_explicit.then(empty) == m_explicit


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def explicit_part (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Alternate inferred-length and explicit-length explicit motifs."""

	_ = chord

	if p.cycle % 2 == 0:
		p.motif(m_inferred)
	else:
		p.motif(m_explicit.slice(0.0, 4.0))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
