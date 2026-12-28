"""Didactic example 05 - comp.chords declarative accompaniment parts.

Focuses on ``Composition.chords()`` (keyword-only, self-contained - no
``comp.harmony()`` required):

- ``channel``: MIDI output channel for the part.
- ``progression``: Style name (``"functional_major"``) or explicit chord list.
- ``harmonic_rhythm``: Scalar, cycling list, or ``between(low, high, step=...)``.
- ``bars`` / ``beats``: Window length (mutually exclusive: ``bars=4`` vs
  ``beats=16.0`` in 4/4 time).
- ``voicing``: Fixed voice count (``3``) vs density range (``(3, 5)``).
- ``velocity``: Fixed ``int`` (``78``) vs ``(low, high)`` range (``(60, 102)``).
- ``detached``: Articulation gap subtracted from each chord's duration
  (``0.05`` beats).
- ``root``: MIDI pitch centre for voicings (``48`` vs ``60``).
- ``key``: Key name for generated progressions (``"C"``).
- ``seed``: Realisation seed; the progression is realised once up front and
  loops identically every cycle.

Renders 16 bars to ``05_comp_chords.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

composition = subsequence.Composition(bpm=104, key="C", scale="ionian", seed=50)

# (1) Equivalent windows: bars=4 vs beats=16.0.
p_bars = composition.chords(
	channel=1,
	progression=["Cmaj7", "Am7", "Fmaj7", "G7"],
	harmonic_rhythm=4.0,
	bars=4,
	voicing=3,
	velocity=78,
	root=60,
	seed=11,
)
p_beats = composition.chords(
	channel=2,
	progression=["Cmaj7", "Am7", "Fmaj7", "G7"],
	harmonic_rhythm=4.0,
	beats=16.0,
	voicing=(3, 5),
	velocity=(60, 102),
	root=48,
	detached=0.05,
	seed=11,
)

# (2) Style-generated accompaniment with key="C" and stepped between rhythm.
p_style = composition.chords(
	channel=3,
	progression="functional_major",
	harmonic_rhythm=subsequence.between(2.0, 4.0, step=2.0),
	bars=4,
	voicing=3,
	velocity=74,
	root=60,
	key="C",
	seed=22,
)

assert p_bars.length == 16.0
assert p_beats.length == 16.0
assert [(ev.start, ev.length) for ev in p_bars.events()] == [
	(ev.start, ev.length) for ev in p_beats.events()
]
assert p_style.length == 16.0

print("bars=4 events: ", [(ev.chord.name(), ev.start, ev.length) for ev in p_bars.events()])
print("style events:  ", [(ev.chord.name(), ev.start, ev.length) for ev in p_style.events()])

if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
