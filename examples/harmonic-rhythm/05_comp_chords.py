"""Didactic example 05 - comp.chords declarative accompaniment parts.

Demonstrates ``Composition.chords()`` building self-contained accompaniment
parts without needing ``comp.harmony()``:

- Explicit chord list with fixed ``voicing=3`` and ``bars=4``.
- Wide ``voicing=(3, 5)`` and dynamic ``velocity=(60, 102)`` with
  ``beats=16.0`` and ``detached=0.05``.
- Style-generated ``"functional_major"`` accompaniment using stepped
  ``between(2.0, 4.0, step=2.0)`` harmonic rhythm.

Renders 16 bars to ``05_comp_chords.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

composition = subsequence.Composition(bpm=104, key="C", scale="ionian", seed=50)

composition.chords(
	channel=1,
	progression=["Cmaj7", "Am7", "Fmaj7", "G7"],
	harmonic_rhythm=4.0,
	bars=4,
	voicing=3,
	velocity=(66, 82),
	root=60,
	seed=11,
)
composition.chords(
	channel=2,
	progression=["Cmaj7", "Am7", "Fmaj7", "G7"],
	harmonic_rhythm=4.0,
	beats=16.0,
	voicing=(3, 5),
	velocity=(60, 96),
	root=48,
	detached=0.08,
	seed=11,
)
composition.chords(
	channel=3,
	progression="functional_major",
	harmonic_rhythm=subsequence.between(2.0, 4.0, step=2.0),
	bars=4,
	voicing=3,
	velocity=(58, 76),
	root=72,
	key="C",
	detached=0.1,
	seed=22,
)

if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
