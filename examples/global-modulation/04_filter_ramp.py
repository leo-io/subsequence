"""Guide example 07 - continuous CC 74 filter ramp across eight bars.

Defines a single 32-beat conductor line from 20 to 127 and joins per-bar
``p.cc_ramp()`` segments using ``p.signal()`` for the current bar start and
``p.conductor.get()`` for the next bar boundary. There is no reset at bar
lines.

Run: ``uv run python examples/global-modulation/04_filter_ramp.py``
Inputs: none.
Expected output: renders 8 bars to ``04_filter_ramp.mid`` with a smooth,
monotonically rising CC 74 curve from 20 to 127.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

composition = subsequence.Composition(bpm=120, key="E", scale="minor", seed=42)
composition.harmony(progression=["Em7", "Cmaj7", "Am7", "B7"], cycle_beats=8)
composition.conductor.line(name="cutoff", start_val=20.0, end_val=127.0, duration_beats=32.0, start_beat=0.0, loop=False)


@composition.pattern(channel=1, beats=4)
def pad (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Sustain a chord pad while stitching continuous CC 74 ramps bar by bar."""

	p.chord(chord, root=64, count=4, velocity=(68, 78), legato=0.98)

	start_cutoff = round(p.signal("cutoff"))
	end_cutoff = round(p.conductor.get("cutoff", p.start_beat + p.bar_beats))
	p.cc_ramp(74, start_cutoff, end_cutoff, beat_start=0.0, beat_end=p.bar_beats, resolution=2)


if __name__ == "__main__":

	composition.render(bars=8, filename=OUTPUT_MIDI, split_channels=False)
	print(f"Rendered 8-bar continuous CC 74 ramp (20 -> 127) to {OUTPUT_MIDI}")
