# Progress

## 2026-04-14
- Started Python calculator task.
- Confirmed workspace has no existing files.
- Created initial planning files required by `planning-with-files`.
- Added `calculator.py` with safe AST-based arithmetic evaluation and a REPL.
- Added `test_calculator.py` with focused unittest coverage.
- Ran `python -m unittest`: 5 tests passed.
- Continued with a small enhancement: whitelisted math functions/constants and one-shot CLI evaluation.
- Updated tests for math names, unsupported calls, and math domain errors.
- Ran `python -m unittest`: 7 tests passed.
- Ran CLI checks: `python calculator.py "1 + 2 * 3"` returned `7`; `python calculator.py "sqrt(9)"` returned `3.0`.
- Started UI update: add Tkinter desktop interface while preserving CLI calculation and a `--cli` mode.
- Adjusted the help-command test to capture stdout so test output stays clean.
- Ran `python -m unittest`: 8 tests passed.
- Ran CLI checks: `python calculator.py "sqrt(9) + 1"` returned `4.0`; `python calculator.py --help` printed usage.
- Ran Tkinter import check: `tkinter ok`.
