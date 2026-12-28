"""Didactic example 05 - p.slide selective TB-303-style pitch slides.

Focuses on ``PatternBuilder.slide()`` on a 16-step bassline:

- ``notes``: 0-based or negative note indices to slide *into* (e.g. ``[1, 3]``).
- ``steps``: Step grid indices to slide *into* (e.g. ``[4, 12]``).
  ``notes`` and ``steps`` are mutually exclusive - passing neither or both
  raises ``ValueError``.
- ``time``, ``shape``, ``resolution``, ``bend_range``: Held fixed across all
  comparisons so ``extend`` and ``wrap`` isolate cleanly.
- ``extend``: When ``True`` (default), lengthens the preceding note to meet the
  slide target (303-style legato without retrigger gap); when ``False``, leaves
  the preceding note's duration untouched.
- ``wrap``: When ``True`` (default), includes a wrap-around slide from the last
  note back toward the first; when ``False``, omits it.

Renders 16 bars to ``05_p_slide.mid``.
"""

import pathlib

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

BASS_STEPS = [0, 4, 8, 12]
BASS_PITCHES = [36, 38, 36, 37]  # intervals <= 2 semitones for bend_range=2.0

composition = subsequence.Composition(bpm=124, key="C", scale="chromatic", seed=42)


@composition.pattern(channel=1, beats=4)
def slide_bassline (p: subsequence.PatternBuilder) -> None:

	"""Select identical targets via notes=[1, 3] vs steps=[4, 12], toggling extend and wrap."""

	if p.cycle == 0:
		for bad_kwargs in ({}, {"notes": [1], "steps": [4]}):
			try:
				p.slide(**bad_kwargs)
				raise AssertionError(f"Expected ValueError for slide({bad_kwargs})")
			except ValueError:
				pass

	p.sequence(steps=BASS_STEPS, pitches=BASS_PITCHES, velocity=96, durations=0.55)

	phase = p.cycle % 4
	if phase == 0:
		p.slide(notes=[1, 3], time=0.2, shape="linear", resolution=1, bend_range=2.0, wrap=True, extend=True)
	elif phase == 1:
		p.slide(steps=[4, 12], time=0.2, shape="linear", resolution=1, bend_range=2.0, wrap=True, extend=True)
	elif phase == 2:
		p.slide(notes=[1, 3], time=0.2, shape="linear", resolution=1, bend_range=2.0, wrap=True, extend=False)
	else:
		p.slide(steps=[4, 12], time=0.2, shape="linear", resolution=1, bend_range=2.0, wrap=False, extend=True)


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
