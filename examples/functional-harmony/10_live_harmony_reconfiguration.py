"""Example 10 - live harmony reconfiguration via a second harmony() call.

Starts a ``functional_major`` walk with high ``key_pull=0.95`` and lowers it
to ``key_pull=0.15`` at bar 5 via a second ``harmony(key_pull=0.15)`` call
while keeping ``style`` and ``cycle_beats`` unchanged.

Listen for:
- Bars 1-4: strong pull towards the tonic.
- Bars 5-16: looser harmonic movement.

Run: ``uv run python examples/functional-harmony/10_live_harmony_reconfiguration.py``
Inputs: none.
Expected output: renders 16 bars to ``10_live_harmony_reconfiguration.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))
SEED = 7
SWITCH_BAR = 4

composition = subsequence.Composition(bpm=112, key="C", scale="ionian", seed=SEED)
composition.harmony(style="functional_major", cycle_beats=4, dominant_7th=True, key_pull=0.95)


@composition.pattern(channel=1, beats=4, voice_leading=True)
def pad (p, chord):

	"""Voice each chord as the tonal pull changes."""

	p.chord(chord, root=60, count=4, velocity=(64, 80), legato=0.9)


@composition.pattern(channel=2, beats=4)
def bass (p, chord):

	"""Ground each harmony change on the downbeat."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.5, velocity=(80, 92))


def shift_key_pull (bar_index: int) -> None:

	"""Lower key_pull at bar 5 without altering style or cycle_beats."""

	if bar_index == SWITCH_BAR:
		composition.harmony(key_pull=0.15)


composition.on_event("bar", shift_key_pull)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
