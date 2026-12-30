"""Example 03 - inspecting Progression unbound and resolved in two keys.

Creates a Roman-numeral/degree progression and prints
``Progression.describe()`` unbound, resolved in C major, and resolved in
G major so identical degrees can be compared directly with their resolved
chord names. Runs purely in the terminal with no MIDI hardware.

Run: ``uv run python examples/composition-inspection/03_describe_progression.py``
Inputs: none.
Expected output: prints the progression unbound and resolved in C and G major.
"""

import subsequence


def main () -> None:

	"""Print Progression.describe() unbound and in two keys."""

	prog = subsequence.progression([1, 6, 4, 5], beats=4.0)

	print("Unbound (relative degrees):")
	print(prog.describe())
	print("\nResolved in C ionian:")
	print(prog.describe(key="C", scale="ionian"))
	print("\nResolved in G ionian:")
	print(prog.describe(key="G", scale="ionian"))


if __name__ == "__main__":

	main()
