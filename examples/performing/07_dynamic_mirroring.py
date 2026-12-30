"""Example 07 - dynamic mirroring with mirror(), unmirror(), and unmirror_all().

Registers a single bass pattern on channel 1, then dynamically adds mirror
destinations on channels 2 and 3, removes channel 2 with ``unmirror()``, and
finally clears all remaining mirrors with ``unmirror_all()``. The primary
part continues uninterrupted throughout.

Listen for:
- Bar 1: primary bass on channel 1 only.
- Bars 2-3: doubled on channels 1, 2 and 3.
- Bar 4: channel 2 removed (channels 1 and 3 continue).
- Bars 5-6: all mirrors removed (channel 1 continues alone).

Run: ``uv run python examples/performing/07_dynamic_mirroring.py``
Inputs: none.
Expected output: renders 6 bars to ``07_dynamic_mirroring.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))
PRIMARY_DEVICE = 0

composition = subsequence.Composition(bpm=116, key="C", scale="minor", seed=42)
composition.harmony(progression=["Cm", "Ab", "Eb", "Bb"], cycle_beats=4)


@composition.pattern(channel=1, beats=4)
def bass (p, chord):

	"""Primary eighth-note bass line that continues throughout mirror changes."""

	root = chord.bass_note(48, octave_offset=-1)
	fifth = root + 7
	for step in range(8):
		pitch = root if step % 2 == 0 else fifth
		p.note(pitch, beat=step * 0.5, duration=0.4, velocity=(84, 98))


def cues (bar_index: int) -> None:

	"""Add, selectively remove, and clear mirror destinations on bar cues."""

	if bar_index == 1:
		composition.mirror("bass", device=PRIMARY_DEVICE, channel=2)
		composition.mirror("bass", device=PRIMARY_DEVICE, channel=3)
	elif bar_index == 3:
		composition.unmirror("bass", device=PRIMARY_DEVICE, channel=2)
	elif bar_index == 4:
		composition.unmirror_all("bass")


composition.on_event("bar", cues)


if __name__ == "__main__":

	composition.render(bars=6, filename=OUTPUT_MIDI, split_channels=False)
