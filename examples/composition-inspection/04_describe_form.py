"""Example 04 - inspecting a complete arrangement with Form.describe().

Builds a multi-section arrangement with ``Form`` and ``Section`` and displays
its structure using ``Form.describe()``.

Run: ``uv run python examples/composition-inspection/04_describe_form.py``
Inputs: none.
Expected output: prints one line per section.
"""

import subsequence


def main () -> None:

	"""Display the arrangement in playback order."""

	plan = [
		("intro", 4),
		("verse", 8),
		("chorus", 8),
		("bridge", 4),
		("outro", 4),
	]
	form = subsequence.Form([
		subsequence.Section(name, bars=bars) for name, bars in plan
	])

	print("Arrangement plan:")
	print(form.describe())


if __name__ == "__main__":

	main()
