"""A small calculator with safe expression evaluation and a Tkinter UI."""

from __future__ import annotations

import ast
import math
import operator
import sys
from functools import partial
from typing import Callable, Dict, Sequence, Union


Number = Union[int, float]


class CalculatorError(ValueError):
    """Raised when an expression cannot be calculated."""


BINARY_OPERATORS: Dict[type, Callable[[Number, Number], Number]] = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

UNARY_OPERATORS: Dict[type, Callable[[Number], Number]] = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}

FUNCTIONS: Dict[str, Callable[..., Number]] = {
    "abs": abs,
    "ceil": math.ceil,
    "cos": math.cos,
    "floor": math.floor,
    "log": math.log,
    "log10": math.log10,
    "round": round,
    "sin": math.sin,
    "sqrt": math.sqrt,
    "tan": math.tan,
}

CONSTANTS: Dict[str, Number] = {
    "e": math.e,
    "pi": math.pi,
    "tau": math.tau,
}


def evaluate_expression(expression: str) -> Number:
    """Evaluate a supported arithmetic expression."""
    expression = expression.strip()
    if not expression:
        raise CalculatorError("Expression cannot be empty.")

    try:
        tree = ast.parse(expression, mode="eval")
        return _evaluate_node(tree.body)
    except SyntaxError as exc:
        raise CalculatorError("Invalid expression.") from exc
    except ZeroDivisionError as exc:
        raise CalculatorError("Division by zero.") from exc
    except ValueError as exc:
        raise CalculatorError("Math domain error.") from exc
    except OverflowError as exc:
        raise CalculatorError("Result is too large.") from exc


def _evaluate_node(node: ast.AST) -> Number:
    if isinstance(node, ast.Constant):
        if type(node.value) in (int, float):
            return node.value
        raise CalculatorError("Only numbers are supported.")

    if isinstance(node, ast.BinOp):
        operation = BINARY_OPERATORS.get(type(node.op))
        if operation is None:
            raise CalculatorError("Unsupported binary operator.")
        return operation(_evaluate_node(node.left), _evaluate_node(node.right))

    if isinstance(node, ast.UnaryOp):
        operation = UNARY_OPERATORS.get(type(node.op))
        if operation is None:
            raise CalculatorError("Unsupported unary operator.")
        return operation(_evaluate_node(node.operand))

    if isinstance(node, ast.Name):
        if node.id in CONSTANTS:
            return CONSTANTS[node.id]
        raise CalculatorError(f"Unknown name: {node.id}.")

    if isinstance(node, ast.Call):
        if not isinstance(node.func, ast.Name):
            raise CalculatorError("Unsupported function call.")
        if node.keywords:
            raise CalculatorError("Keyword arguments are not supported.")

        function = FUNCTIONS.get(node.func.id)
        if function is None:
            raise CalculatorError(f"Unsupported function: {node.func.id}.")

        arguments = [_evaluate_node(argument) for argument in node.args]
        return function(*arguments)

    raise CalculatorError("Unsupported expression.")


def run_repl() -> None:
    print("Python calculator")
    print("Type an expression, or type 'help' for examples. Type 'quit' to exit.")

    while True:
        try:
            expression = input("calc> ")
        except EOFError:
            print()
            break

        if expression.strip().lower() in {"exit", "q", "quit"}:
            break

        if expression.strip().lower() in {"help", "?"}:
            print("Examples: 2 + 3 * 4, sqrt(9), sin(pi / 2), log(100, 10)")
            continue

        try:
            print(evaluate_expression(expression))
        except CalculatorError as exc:
            print(f"Error: {exc}")


def run_gui() -> None:
    import tkinter as tk
    from tkinter import ttk

    root = tk.Tk()
    root.title("Python Calculator")
    root.resizable(False, False)

    expression_var = tk.StringVar()
    result_var = tk.StringVar(value="Ready")

    main_frame = ttk.Frame(root, padding=12)
    main_frame.grid(row=0, column=0, sticky="nsew")

    entry = ttk.Entry(main_frame, textvariable=expression_var, justify="right", width=34)
    entry.grid(row=0, column=0, columnspan=5, sticky="ew", pady=(0, 8))
    entry.focus()

    result_label = ttk.Label(main_frame, textvariable=result_var, anchor="e")
    result_label.grid(row=1, column=0, columnspan=5, sticky="ew", pady=(0, 8))

    def append_text(text: str) -> None:
        entry.insert(tk.INSERT, text)
        entry.focus()

    def clear() -> None:
        expression_var.set("")
        result_var.set("Ready")
        entry.focus()

    def backspace() -> None:
        cursor = entry.index(tk.INSERT)
        if cursor > 0:
            entry.delete(cursor - 1, cursor)
        entry.focus()

    def calculate() -> None:
        try:
            result = evaluate_expression(expression_var.get())
        except CalculatorError as exc:
            result_var.set(f"Error: {exc}")
            return

        result_var.set(str(result))
        expression_var.set(str(result))
        entry.icursor(tk.END)
        entry.focus()

    buttons = [
        ("7", "8", "9", "/", "sqrt("),
        ("4", "5", "6", "*", "**"),
        ("1", "2", "3", "-", "("),
        ("0", ".", "%", "+", ")"),
        ("pi", "e", "sin(", "cos(", "log("),
    ]

    for row_index, row in enumerate(buttons, start=2):
        for column_index, label in enumerate(row):
            button = ttk.Button(
                main_frame,
                text=label,
                command=partial(append_text, label),
                width=7,
            )
            button.grid(row=row_index, column=column_index, padx=2, pady=2)

    ttk.Button(main_frame, text="Clear", command=clear, width=7).grid(
        row=7, column=0, padx=2, pady=(8, 2)
    )
    ttk.Button(main_frame, text="Back", command=backspace, width=7).grid(
        row=7, column=1, padx=2, pady=(8, 2)
    )
    ttk.Button(main_frame, text="//", command=partial(append_text, "//"), width=7).grid(
        row=7, column=2, padx=2, pady=(8, 2)
    )
    ttk.Button(main_frame, text="tan(", command=partial(append_text, "tan("), width=7).grid(
        row=7, column=3, padx=2, pady=(8, 2)
    )
    ttk.Button(main_frame, text="=", command=calculate, width=7).grid(
        row=7, column=4, padx=2, pady=(8, 2)
    )

    root.bind("<Return>", lambda _event: calculate())
    root.bind("<Escape>", lambda _event: clear())

    root.mainloop()


def main(argv: Sequence[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args:
        run_gui()
        return 0

    if args == ["--cli"]:
        run_repl()
        return 0

    if args in (["--help"], ["-h"]):
        print("Usage:")
        print("  python calculator.py             # open the desktop UI")
        print("  python calculator.py --cli       # open command-line input mode")
        print('  python calculator.py "1 + 2 * 3" # calculate once')
        return 0

    expression = " ".join(args)
    try:
        print(evaluate_expression(expression))
        return 0
    except CalculatorError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
