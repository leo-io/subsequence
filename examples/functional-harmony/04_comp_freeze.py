"""Didactic example 04 - comp.freeze advancing live harmony capture.

Demonstrates ``Composition.freeze()`` capturing reusable ``Progression``
material while **advancing** the live harmony engine state:

- ``bars``: Number of bars to advance and capture.
- ``end``: Optional destination chord for the captured window.
- ``pins``: Optional 1-based slot overrides within the window.
- ``avoid``: Optional chords to exclude during the window.
- ``cadence``: Optional cadence flavour for the final bar (e.g. ``"open"``).

Unlike ``comp.form_freeze()`` (which walks a clone without advancing live form
state), calling ``comp.freeze(bars=4)`` twice consecutively continues the
harmonic walk from the end of the first window, preserving ``trailing_history``.

Renders 16 bars to ``04_comp_freeze.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

CHORD_CHANNEL = 1
BASS_CHANNEL = 2


def _fresh_comp (seed: int = 42) -> subsequence.Composition:

	"""Create a fresh composition with live functional_major harmony."""

	comp = subsequence.Composition(bpm=112, key="C", scale="ionian", seed=seed)
	comp.harmony(style="functional_major", cycle_beats=4)
	return comp


# Consecutive freeze calls advance the live engine state.
advancing_comp = _fresh_comp()
window_1 = advancing_comp.freeze(bars=4)
window_2 = advancing_comp.freeze(bars=4)

assert len(window_1.spans) == 4
assert len(window_2.spans) == 4
assert window_1.spans != window_2.spans

# Constrained freeze calls in separate fresh compositions.
pinned_window = _fresh_comp().freeze(bars=4, pins={1: "I"})
assert pinned_window.spans[0].chord.name() == "C"

avoided_window = _fresh_comp().freeze(bars=4, avoid=["vi"])
for span in avoided_window.spans:
	assert span.chord.name() != "Am"

ended_window = _fresh_comp().freeze(bars=4, end="I")
assert ended_window.spans[-1].chord.name() == "C"

open_window = _fresh_comp().freeze(bars=4, cadence="open")
assert len(open_window.spans) == 4

# Render 16 bars: window_1 (bars 1-4) + window_2 (bars 5-8) + pinned (9-12) + open (13-16).
full_progression = subsequence.Progression(
	window_1.spans + window_2.spans + pinned_window.spans + open_window.spans
)

composition = subsequence.Composition(bpm=112, key="C", scale="ionian", seed=42)
composition.harmony(progression=full_progression, cycle_beats=4)


@composition.pattern(channel=CHORD_CHANNEL, beats=4)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Play each captured window as sustained four-note chords."""

	p.chord(chord.tones(root=60, count=4), velocity=78, duration=3.6)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Root bass line marking each bar of the captured sequence."""

	p.note(chord.tones(root=36, count=1)[0], beat=0.0, velocity=92, duration=3.4)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
