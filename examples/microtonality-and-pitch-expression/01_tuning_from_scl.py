"""Didactic example 01 - Tuning factories and cent-offset representations.

Demonstrates constructing ``subsequence.Tuning`` objects via ``from_scl()``,
``from_scl_string()``, ``from_cents()``, ``from_ratios()``, and ``equal()``.
Two 8-bar sections compare 19-TET (octave period) against 13-step
Bohlen-Pierce (tritave period) with dynamic phrasing over a soft pedal.

Renders 16 bars to ``01_tuning_from_scl.mid``.
"""

import math
import pathlib
import tempfile

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

JI_RATIOS = [9 / 8, 5 / 4, 4 / 3, 3 / 2, 5 / 3, 15 / 8, 2 / 1]
JI_CENTS = [1200.0 * math.log2(r) for r in JI_RATIOS]
JI_SCL_TEXT = """! ji_major.scl
!
5-limit Just Intonation major
 7
!
 9/8
 5/4
 4/3
 3/2
 5/3
 15/8
 2/1
"""

with tempfile.TemporaryDirectory() as tmpdir:
	scl_path = pathlib.Path(tmpdir) / "ji_major.scl"
	scl_path.write_text(JI_SCL_TEXT, encoding="utf-8")
	_ji_from_scl = subsequence.Tuning.from_scl(scl_path)

_ji_from_str = subsequence.Tuning.from_scl_string(JI_SCL_TEXT)
_ji_from_cents = subsequence.Tuning.from_cents(JI_CENTS, description="5-limit JI major")
_ji_from_ratios = subsequence.Tuning.from_ratios(JI_RATIOS, description="5-limit JI major")

TET_19 = subsequence.Tuning.equal(19, period=1200.0)
BP_13 = subsequence.Tuning.equal(13, period=1901.955)
MELODY_DEGREES = [60, 62, 64, 65, 67, 69, 71, 72]

composition = subsequence.Composition(bpm=108, key="C", scale="major", seed=42)
composition.form([
	subsequence.Section("tet_19", bars=8),
	subsequence.Section("bohlen_pierce", bars=8),
], loop=True)


@composition.pattern(channel=1, beats=4)
def equal_temperament_comparison (p: subsequence.PatternBuilder) -> None:

	"""Compare 19-TET against Bohlen-Pierce tritave tuning."""

	line = MELODY_DEGREES if p.cycle % 2 == 0 else list(reversed(MELODY_DEGREES))
	p.sequence(steps=[0, 2, 4, 6, 8, 10, 12, 14], pitches=line, velocity=(72, 92), durations=0.45)

	tuning = BP_13 if (p.section is not None and p.section.name == "bohlen_pierce") else TET_19
	p.apply_tuning(tuning, bend_range=2.0, reference_note=60)


@composition.pattern(channel=2, beats=4)
def tonic_pedal (p: subsequence.PatternBuilder) -> None:

	"""Hold a quiet C3 reference drone beneath both microtonal systems."""

	p.note(48, beat=0.0, duration=3.6, velocity=(58, 70))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
