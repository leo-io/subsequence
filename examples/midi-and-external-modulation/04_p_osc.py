"""Didactic example 04 - p.osc and p.osc_ramp scheduled Open Sound Control messages.

Focuses on ``PatternBuilder.osc()`` and ``PatternBuilder.osc_ramp()`` and their
parameters:

- ``address``: OSC address path string (e.g. ``"/synth/mode"``,
  ``"/synth/cutoff"``).
- ``*args`` (``p.osc``): Variadic typed OSC arguments (``str``, ``int``,
  ``float``, ``bytes``).
- ``beat`` (``p.osc``): Beat position within the pattern.
- ``start`` / ``end`` (``p.osc_ramp``): Float endpoints interpolated across the
  ramp span.
- ``beat_start`` / ``beat_end``: Ramp window in beats (``beat_end=None``
  defaults to pattern length).
- ``resolution``: Control steps between emitted OSC messages (default ``4``).
  Larger values reduce message density (``resolution=2`` vs ``8``).
- ``shape``: Easing curve name (e.g. ``"linear"``, ``"exponential"``).

Note: OSC messages are stored on ``pattern.osc_events`` and do not write audio
or MIDI bytes into the rendered ``.mid`` file. Live network transmission uses
``composition.osc(...)`` before ``composition.play()``.

Renders 16 bars to ``04_p_osc.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

SYNTH_CHANNEL = 1

composition = subsequence.Composition(bpm=120, key="F", scale="minor", seed=42)
composition.harmony(style="aeolian_minor", cycle_beats=4, key_pull=0.3)

# Verify discrete typed args and float ramp density/shape directly on Pattern.
p_disc = subsequence.pattern.Pattern(channel=1, length=4)
subsequence.PatternBuilder(p_disc, cycle=0).osc("/synth/mode", "saw", 1, 0.75, beat=0.5)
assert len(p_disc.osc_events) == 1
assert p_disc.osc_events[0].address == "/synth/mode"
assert p_disc.osc_events[0].args == ("saw", 1, 0.75)

p_dense = subsequence.pattern.Pattern(channel=1, length=4)
subsequence.PatternBuilder(p_dense, cycle=0).osc_ramp(
	"/synth/cutoff", 200.0, 4800.0, beat_start=0.0, beat_end=3.0, resolution=2, shape="exponential",
)
p_coarse = subsequence.pattern.Pattern(channel=1, length=4)
subsequence.PatternBuilder(p_coarse, cycle=0).osc_ramp(
	"/synth/cutoff", 200.0, 4800.0, beat_start=0.0, beat_end=3.0, resolution=8, shape="linear",
)
assert len(p_dense.osc_events) > len(p_coarse.osc_events)
assert isinstance(p_dense.osc_events[0].args[0], float)
assert p_dense.osc_events[0].args[0] < p_dense.osc_events[-1].args[0]


@composition.pattern(channel=SYNTH_CHANNEL, beats=4)
def osc_automation (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	"""Schedule discrete typed OSC messages and varied float OSC ramps."""

	phase = p.cycle % 4
	p.chord(chord.tones(root=53, count=3), beat=0.0, duration=3.5, velocity=76)

	if phase == 0:
		p.osc("/synth/mode", "saw", 1, 0.75, beat=0.5)

	elif phase == 1:
		p.osc_ramp("/synth/cutoff", 200.0, 4800.0, beat_start=0.0, beat_end=3.0, resolution=4, shape="exponential")

	elif phase == 2:
		p.osc_ramp("/synth/cutoff", 4800.0, 300.0, beat_start=0.5, beat_end=3.5, resolution=2, shape="linear")

	else:
		p.osc_ramp("/synth/resonance", 0.1, 0.85, beat_start=0.0, beat_end=None, resolution=8, shape="ease_in_out")


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
