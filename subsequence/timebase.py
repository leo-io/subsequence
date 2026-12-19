"""The one place a time in beats, bars, seconds or MIDI ticks becomes a pulse, and back.

A composition keeps its own resolution: ``Composition(ppqn=960)`` counts 960
pulses to a quarter note, and every pattern, the clock and the exporter read
that number from the composition rather than from a module constant.  Four
rates are kept apart, because each answers a different question:

- **ppqn** - where things can land.  Notes, controllers and callbacks sit on
  whole pulses of it.  It must be a positive multiple of 24, so a MIDI clock
  tick is always a whole number of pulses and so is every note unit a time
  signature can name down to a thirty-second.  The default is 960.
- **export_ppqn** - the ticks per beat a written or recorded ``.mid`` file
  states.  By default 960, or the internal resolution if that is finer, so a
  file never loses what was played.
- **control_ppqn** - how densely a ramp sends.  ``cc_ramp()``,
  ``pitch_bend_ramp()``, the NRPN, RPN and OSC ramps, glides and a tempo
  ramp step once per control step (``resolution=`` counts them), so a finer
  ppqn does not send more messages down a MIDI cable.  It must divide ppqn.
  The default, 24, is the density Subsequence has always had.
- **wake_ppqn** - the slowest the real-time clock wakes when nothing is due.
  The clock goes from one due pulse to the next rather than visiting every
  pulse, so this only bounds how late something it is not told about (input
  arriving on another thread) can be noticed.  It must divide ppqn.

MIDI clock itself (0xF8) is always 24 to the quarter note, which is
``MIDI_CLOCK_PPQN``: one is sent every ``ppqn / 24`` pulses, and an incoming
one advances the piece by that many.

Rounding policy
---------------

Each conversion rounds one way, the same at every resolution, and at 24 PPQN
every one of them gives exactly the numbers Subsequence gave before the
resolution became configurable:

- **Positions** truncate toward zero, except that a value within a millionth
  of a pulse of a whole one is taken as that whole one
  (:func:`subsequence.constants.pulses.beats_to_pulses`).  Float noise in a
  third of a beat cannot move a note a pulse early, and a grid that really
  falls between pulses keeps the positions it has always had.
- **Durations** convert as positions do, and are never shorter than a pulse.
- **Negative beats** count back from the end of the pattern and wrap into it.
- **Feel** - swing, a groove, ``randomize()`` - moves a note by a fraction of
  a beat and rounds the moved position to the nearest pulse (Python's
  ``round``, so a half rounds to even).
- **Ramps** step on the control grid from where they start, and always land
  on their end value.
- **Live quantisation** starts a part on the next whole multiple of its
  quantum.
- **Export** converts each event's absolute pulse to a tick, rounding a half
  up, before any delta time is taken, so rounding never accumulates along a
  track.
"""

import dataclasses
import typing

import subsequence.constants.pulses
import subsequence.metre


# MIDI clock is 24 ticks to the quarter note, whatever the internal resolution.
MIDI_CLOCK_PPQN: int = 24

# The resolution Subsequence ran at before it was configurable.
LEGACY_PPQN: int = 24

DEFAULT_PPQN: int = 960
DEFAULT_EXPORT_PPQN: int = 960
DEFAULT_CONTROL_PPQN: int = 24
DEFAULT_WAKE_PPQN: int = 24

# Resolutions tested on every change.  Any positive multiple of 24 works.
SUPPORTED_PPQN: typing.Tuple[int, ...] = (24, 48, 96, 192, 240, 480, 960, 1920)

# Above this a MIDI file's division field (15 bits) cannot state the rate.
_MAX_FILE_PPQN: int = 32767


def check_ppqn (ppqn: typing.Any, what: str = "ppqn") -> int:

	"""Return *ppqn* as an int, or raise ValueError saying why it cannot be a resolution.

	A resolution must be a whole number of pulses that is a positive multiple
	of 24: MIDI clock sends 24 ticks to the beat, and each must be a whole
	number of pulses.
	"""

	if isinstance(ppqn, bool) or not isinstance(ppqn, int):
		raise ValueError(f"{what} must be a whole number of pulses per quarter note - got {ppqn!r}")

	if ppqn < MIDI_CLOCK_PPQN or ppqn % MIDI_CLOCK_PPQN != 0:
		raise ValueError(f"{what} must be a positive multiple of {MIDI_CLOCK_PPQN} (24, 48, 96, 480, 960, ...) - got {ppqn}")

	if ppqn > _MAX_FILE_PPQN:
		raise ValueError(f"{what} must be at most {_MAX_FILE_PPQN}, the most a MIDI file can state - got {ppqn}")

	return ppqn


def check_divisor_rate (rate: typing.Any, ppqn: int, what: str) -> int:

	"""Return *rate* as an int, or raise ValueError unless it is a whole number of pulses that divides *ppqn*.

	Used for ``control_ppqn`` and ``wake_ppqn``: each is a grid laid on the
	internal pulses, so each of its steps must be a whole number of them.
	"""

	if isinstance(rate, bool) or not isinstance(rate, int) or rate < 1:
		raise ValueError(f"{what} must be a positive whole number - got {rate!r}")

	if ppqn % rate != 0:
		raise ValueError(f"{what} must divide ppqn={ppqn} evenly - got {rate}")

	return rate


def check_export_ppqn (export_ppqn: typing.Any, ppqn: int) -> int:

	"""Resolve the export resolution: *export_ppqn* if given, else 960 or *ppqn*, whichever is finer."""

	if export_ppqn is None:
		return max(DEFAULT_EXPORT_PPQN, ppqn)

	if isinstance(export_ppqn, bool) or not isinstance(export_ppqn, int) or export_ppqn < 1:
		raise ValueError(f"export_ppqn must be a positive whole number of ticks per quarter note - got {export_ppqn!r}")

	if export_ppqn > _MAX_FILE_PPQN:
		raise ValueError(f"export_ppqn must be at most {_MAX_FILE_PPQN}, the most a MIDI file can state - got {export_ppqn}")

	return export_ppqn


def _divide_half_up (numerator: int, denominator: int) -> int:

	"""``numerator / denominator`` rounded to the nearest whole number, a half rounding up."""

	return (2 * numerator + denominator) // (2 * denominator)


@dataclasses.dataclass (frozen=True)
class Timebase:

	"""A resolution, and every conversion between it and beats, bars, seconds and ticks.

	Immutable: a composition's resolution is fixed when it is made, and a
	running clock never sees it change.

	Parameters:
		ppqn: Pulses per quarter note - a positive multiple of 24.
	"""

	ppqn: int = DEFAULT_PPQN

	def __post_init__ (self) -> None:

		"""Refuse a resolution the engine cannot run at."""

		check_ppqn(self.ppqn)

	# ── Beats ────────────────────────────────────────────────────────────

	def beats_to_pulses (self, beats: float) -> int:

		"""A time in beats as whole pulses, by the position rule in the module docstring."""

		return subsequence.constants.pulses.beats_to_pulses(beats, self.ppqn)

	def duration_to_pulses (self, beats: float) -> int:

		"""A length in beats as whole pulses, never shorter than one."""

		return max(1, self.beats_to_pulses(beats))

	def pulses_to_beats (self, pulses: float) -> float:

		"""A pulse count as beats."""

		return pulses / self.ppqn

	def round_offset (self, pulse: float) -> int:

		"""A position moved by a feel (swing, groove, humanise), rounded to the nearest pulse."""

		return int(round(pulse))

	# ── Bars and the metre ───────────────────────────────────────────────

	def pulses_per_bar (self, time_signature: typing.Any) -> int:

		"""How many pulses one bar of *time_signature* lasts."""

		return subsequence.metre.pulses_per_bar(time_signature, self.ppqn)

	def pulses_per_unit (self, time_signature: typing.Any) -> int:

		"""How many pulses one written unit of *time_signature* lasts."""

		return subsequence.metre.pulses_per_unit(time_signature, self.ppqn)

	def bars_to_pulses (self, bars: float, time_signature: typing.Any) -> int:

		"""A number of bars of *time_signature* as whole pulses."""

		return self.beats_to_pulses(bars * subsequence.metre.bar_beats(time_signature))

	# ── Seconds ──────────────────────────────────────────────────────────

	def seconds_per_pulse (self, bpm: float) -> float:

		"""How long one pulse lasts at *bpm*."""

		return 60.0 / (bpm * self.ppqn)

	def pulses_to_seconds (self, pulses: float, bpm: float) -> float:

		"""How long *pulses* last at a steady *bpm*."""

		return pulses * self.seconds_per_pulse(bpm)

	def seconds_to_pulses (self, seconds: float, bpm: float) -> float:

		"""How many pulses (fractional) pass in *seconds* at a steady *bpm*."""

		return seconds / self.seconds_per_pulse(bpm)

	# ── Grids laid on the pulses ─────────────────────────────────────────

	@property
	def clock_divisor (self) -> int:

		"""How many pulses one MIDI clock tick lasts: 40 at 960 PPQN."""

		return self.ppqn // MIDI_CLOCK_PPQN

	def pulses_per_step (self, rate: int) -> int:

		"""How many pulses one step of a grid at *rate* steps per quarter note lasts."""

		return self.ppqn // check_divisor_rate(rate, self.ppqn, "rate")

	def clock_ticks_to_pulse (self, ticks: int) -> int:

		"""The pulse a count of incoming MIDI clock ticks has reached."""

		return ticks * self.clock_divisor

	# ── MIDI file ticks ──────────────────────────────────────────────────

	def to_ticks (self, pulse: float, ticks_per_beat: int) -> int:

		"""An absolute pulse as an absolute MIDI file tick at *ticks_per_beat*, a half rounding up.

		Exact whenever *ticks_per_beat* is a multiple of the resolution.  A
		pulse recorded as a float (the recorder stores them so) is taken at
		its whole value when it is one, which it always is.
		"""

		if float(pulse).is_integer():
			return _divide_half_up(int(pulse) * ticks_per_beat, self.ppqn)

		return int(pulse * ticks_per_beat / self.ppqn + 0.5)

	def from_ticks (self, ticks: int, ticks_per_beat: int) -> int:

		"""An absolute MIDI file tick at *ticks_per_beat* as the nearest pulse, a half rounding up."""

		return _divide_half_up(ticks * self.ppqn, ticks_per_beat)

	def rescale (self, pulses: int, from_ppqn: int) -> int:

		"""A pulse count at *from_ppqn* as the nearest pulse at this resolution."""

		return _divide_half_up(pulses * self.ppqn, from_ppqn)
