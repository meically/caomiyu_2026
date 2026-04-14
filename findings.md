# Findings

## Workspace
- Project directory is empty.
- No existing code style, packaging setup, or tests were found.

## Implementation Notes
- A command-line calculator can be implemented with Python standard library only.
- `ast.parse(..., mode="eval")` can parse arithmetic expressions while allowing explicit control over supported nodes.
- Direct `eval` is intentionally avoided.

