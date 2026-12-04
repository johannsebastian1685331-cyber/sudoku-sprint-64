# 64-Grid Sudoku Sprint entry

`main.py` (Python 3.13, standard library only) reads the single batch file in
`$MAKEFUN_INPUT_DIR` (default `/input`) and writes `<id>.out` to
`$MAKEFUN_OUTPUT_DIR` (default `/output`): one 81-digit solution per line, LF endings.

How it solves each grid:

- Row, column and box "used digit" bitmasks; a blank cell's candidates are the
  complement of its three masks.
- Forced moves: repeated passes place naked singles (one candidate left); when a
  pass finds none, each of the 27 units is scanned for hidden singles (a digit
  with one place left). Contradictions (no candidate, or a digit with no place)
  end the branch.
- When forced moves stall, depth-first search branches on the cell with the
  fewest candidates, copying the small state per branch.

Fully deterministic: no clock, randomness or network. `examples/` holds the
brief's public sample with its expected output.
