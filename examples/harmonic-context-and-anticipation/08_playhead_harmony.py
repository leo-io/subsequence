"""Example 08 - playhead harmony with unequal chord spans.

Binds a progression with unequal spans (2 beats, 1 beat, 1 beat, 4 beats) and
samples ``composition.current_chord()`` from a beat-level event callback.

Listen for:
- Fast harmonic rhythm in bar 1 (half-note followed by two quarter-note chords).
- A full-bar sustained chord in bar 2.

Run: ``uv run python examples/harmonic-context-and-anticipation/08_playhead_harmony.py``
Inputs: none.
Expected output: renders 4 bars to ``08_playhead_harmony.mid`` and displays
the current chord on each beat.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

TIMELINE = subsequence.Progression((
	subsequence.ChordSpan(subsequence.parse_chord("Cmaj7"), 2.0),
	subsequence.ChordSpan(subsequence.parse_chord("Dm7"), 1.0),
	subsequence.ChordSpan(subsequence.parse_chord("G7"), 1.0),
	subsequence.ChordSpan(subsequence.parse_chord("Am7"), 4.0),
))

composition = subsequence.Composition(bpm=104, key="C", scale="ionian", seed=42)
composition.harmony(progression=TIMELINE)


def sample_beat (beat_in_bar: int) -> None:

	"""Display the chord sounding at the playhead."""

	current = composition.current_chord()
	if current is not None:
		print(f"Beat {beat_in_bar + 1}  {current.name()}")


composition.on_event("beat", sample_beat)


@composition.pattern(channel=1, beats=4, voice_leading=True)
def pad (p, chord):

	"""Re-articulate chord hits on the exact unequal boundaries of the 8-beat loop."""

	if p.cycle % 2 == 0:
		p.chord(chord, root=60, count=4, beat=0.0, duration=1.9, velocity=(70, 82))
		c1 = p.harmony.chord_at(2.0)
		c2 = p.harmony.chord_at(3.0)
		if c1 is not None:
			p.chord(c1, root=60, count=4, beat=2.0, duration=0.9, velocity=(68, 80))
		if c2 is not None:
			p.chord(c2, root=60, count=4, beat=3.0, duration=0.9, velocity=(72, 86))
	else:
		p.chord(chord, root=60, count=4, beat=0.0, duration=3.8, velocity=(66, 80))


@composition.pattern(channel=2, beats=4)
def bass (p, chord):

	"""Quarter-note bass anchor following the chord at each beat."""

	for beat in range(4):
		here = p.harmony.chord_at(float(beat)) or chord
		p.note(here.bass_note(48, octave_offset=-1), beat=float(beat), duration=0.85, velocity=(78, 90))


if __name__ == "__main__":

	composition.render(bars=4, filename=OUTPUT_MIDI, split_channels=False)
