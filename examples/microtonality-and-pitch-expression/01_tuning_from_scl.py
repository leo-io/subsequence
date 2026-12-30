"""Play one scale-degree phrase through Scala and ratio tunings.

The first two sections use the same just major scale loaded from a Scala
file and built from ratios. Change 5/4 in the Scala text to 81/64 to hear
a sharper third in the first section only. The last two sections reuse
the degree offsets in 19 equal octave divisions and 13 tritave divisions.
Set the receiving synth to a pitch bend range of +/-2 semitones.

Run: ``uv run python examples/microtonality-and-pitch-expression/01_tuning_from_scl.py``
"""

import pathlib
import tempfile

import subsequence

OUTPUT_MIDI = str(pathlib.Path(__file__).with_suffix(".mid"))

JI_RATIOS = [9 / 8, 5 / 4, 4 / 3, 3 / 2, 5 / 3, 15 / 8, 2 / 1]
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
	scala_major = subsequence.Tuning.from_scl(scl_path)

TUNINGS = {
	"scala": scala_major,
	"ratios": subsequence.Tuning.from_ratios(JI_RATIOS, description="5-limit JI major"),
	"tet_19": subsequence.Tuning.equal(19, period=1200.0),
	"bohlen_pierce": subsequence.Tuning.equal(13, period=1901.955),
}
REFERENCE = 60
DEGREES = [0, 2, 4, 7, 6, 4, 2, 0]

composition = subsequence.Composition(bpm=108, key="C", scale="major", seed=42)
composition.form([subsequence.Section(name, bars=4) for name in TUNINGS], loop=True)


@composition.pattern(channel=1, beats=4)
def tuned_line (p):

	"""Each step above the reference advances one degree in the selected tuning."""

	offsets = DEGREES if p.cycle % 2 == 0 else list(reversed(DEGREES))
	pitches = [REFERENCE + degree for degree in offsets]
	p.sequence(steps=list(range(0, 16, 2)), pitches=pitches, grid=16, velocities=(72, 92), durations=0.45)
	p.apply_tuning(TUNINGS[p.section.name], bend_range=2.0, reference_note=REFERENCE)


@composition.pattern(channel=2, beats=4)
def tonic_pedal (p):

	"""Hold a quiet C3 reference drone beneath all four tunings."""

	p.note(48, beat=0.0, duration=3.6, velocity=(58, 70))


if __name__ == "__main__":

	composition.render(bars=16, filename=OUTPUT_MIDI, split_channels=False)
