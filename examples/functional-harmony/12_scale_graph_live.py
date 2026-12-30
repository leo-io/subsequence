"""Play a frozen opening once, then let the live graph take over.

The opening uses freeze() constraints. The live controls use absolute bar
numbers, including the four bars already occupied by the opening.

Run this file to print the changes and render 12 bars to 12_scale_graph_live.mid.
"""

import pathlib

import subsequence


composition = subsequence.Composition(key="D", bpm=112, seed=42)
composition.harmony(style=subsequence.ScaleGraph("dorian"), cycle_beats=4)

# freeze() captures four changes and advances the graph.
opening = composition.freeze(4, end=1)
composition.harmony(progression=opening)  # Keep the live style for bars 5-12.

# Fix one live chord, then steer the last two changes towards the requested close.
composition.pin_chord(6, 3)
composition.request_cadence("soft", bar=12)


@composition.pattern(channel=1, beats=4)
def chords (p: subsequence.PatternBuilder, chord: subsequence.Chord) -> None:

	# The clock can prepare the next cycle beyond the render boundary.
	if __name__ == "__main__" and p.cycle < 12:
		print("Bar", p.cycle + 1, chord.name())
	p.chord(chord, root=55, velocity=80, duration=3.5)


if __name__ == "__main__":
	composition.render(bars=12, filename=str(pathlib.Path(__file__).with_suffix(".mid")))
