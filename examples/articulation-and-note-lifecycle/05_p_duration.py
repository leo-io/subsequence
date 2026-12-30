"""Didactic example 05 - p.duration contrasting gate articulation.

Demonstrates ``PatternBuilder.duration(beats)`` applying a uniform gate time
to a mixed-duration figure across three contrasting sections:

- ``lyrical``: preserves each note's original mixed duration.
- ``detached``: overrides all durations with a uniform gate derived from the
  16th-note subdivision (``4.0 / 16 * 0.6 = 0.15`` beats).
- ``steady``: overrides all durations with a sustained ``0.9``-beat gate while
  leaving the onset positions unchanged.

Change ``SUBDIVISION`` or ``DETACHED_RATIO`` to tighten or loosen the
staccato feel without editing the phrase itself.

Run: ``uv run python examples/articulation-and-note-lifecycle/05_p_duration.py``
Inputs: none.
Expected output: renders 12 bars to ``05_p_duration.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

LEAD_CHANNEL = 1
BASS_CHANNEL = 2

# One mixed-duration figure shared across all three sections (units: beats).
ONSET_BEATS = [0.0, 1.5, 2.25, 3.0]
ORIGINAL_DURATIONS = [1.25, 0.5, 0.25, 0.75]

# Derive detached gate from the 16th-note subdivision in 4/4.
SUBDIVISION = 16
DETACHED_RATIO = 0.6
DETACHED_GATE = (4.0 / SUBDIVISION) * DETACHED_RATIO
STEADY_GATE = 0.9

composition = subsequence.Composition(bpm=112, key="C", scale="ionian", seed=42)
composition.form([
	subsequence.Section("lyrical", bars=4),
	subsequence.Section("detached", bars=4),
	subsequence.Section("steady", bars=4),
], loop=True)
composition.harmony(progression=["Cmaj7", "Am7", "Fmaj7", "G7"], cycle_beats=4)


@composition.pattern(channel=LEAD_CHANNEL, beats=4)
def phrase (p, chord):

	"""Play the same phrase with original, subdivision-detached, or steady gates."""

	tones = chord.tones(root=60, count=4)
	for pitch, beat, original in zip(tones, ONSET_BEATS, ORIGINAL_DURATIONS):
		p.note(pitch, beat=beat, velocity=(74, 92), duration=original)

	sec_name = p.section.name if p.section is not None else "lyrical"
	if sec_name == "detached":
		p.duration(DETACHED_GATE)
	elif sec_name == "steady":
		p.duration(STEADY_GATE)


@composition.pattern(channel=BASS_CHANNEL, beats=4)
def bass (p, chord):

	"""Anchor each bar with chord.bass_note()."""

	p.note(chord.bass_note(48, octave_offset=-1), beat=0.0, duration=3.0, velocity=(80, 92))


if __name__ == "__main__":

	composition.render(bars=12, filename=OUTPUT_MIDI, split_channels=False)
