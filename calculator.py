"""A small calculator with safe expression evaluation and a Tkinter UI."""

"""这是个最棒的程序"""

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
    root.title("Neon Calculator")
    root.resizable(False, False)
    root.configure(bg="#101114")

    expression_var = tk.StringVar()
    result_var = tk.StringVar(value="System ready")

    colors = {
        "bg": "#101114",
        "panel": "#17191d",
        "display": "#090a0d",
        "text": "#edf7ff",
        "muted": "#8c98a8",
        "cyan": "#1bd8d2",
        "lime": "#c7f464",
        "pink": "#ff4f8b",
        "button": "#22262d",
        "button_active": "#2d333d",
        "operator": "#183236",
        "function": "#2a2734",
        "danger": "#3a1f2b",
    }

    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure("App.TFrame", background=colors["bg"])
    style.configure("Panel.TFrame", background=colors["panel"])
    style.configure(
        "Title.TLabel",
        background=colors["bg"],
        foreground=colors["text"],
        font=("Segoe UI", 14, "bold"),
    )
    style.configure(
        "Hint.TLabel",
        background=colors["bg"],
        foreground=colors["muted"],
        font=("Segoe UI", 9),
    )
    style.configure(
        "Result.TLabel",
        background=colors["display"],
        foreground=colors["lime"],
        font=("Consolas", 14, "bold"),
        padding=(12, 8),
    )
    style.configure(
        "Display.TEntry",
        fieldbackground=colors["display"],
        foreground=colors["text"],
        insertcolor=colors["cyan"],
        bordercolor=colors["cyan"],
        lightcolor=colors["cyan"],
        darkcolor=colors["cyan"],
        padding=(10, 10),
        font=("Consolas", 18),
    )
    style.configure(
        "Key.TButton",
        background=colors["button"],
        foreground=colors["text"],
        bordercolor=colors["button"],
        focusthickness=0,
        focuscolor=colors["button"],
        font=("Segoe UI", 11, "bold"),
        padding=(8, 10),
    )
    style.map("Key.TButton", background=[("active", colors["button_active"])])
    style.configure(
        "Operator.TButton",
        background=colors["operator"],
        foreground=colors["cyan"],
        bordercolor=colors["cyan"],
    )
    style.map("Operator.TButton", background=[("active", "#21484d")])
    style.configure(
        "Function.TButton",
        background=colors["function"],
        foreground="#f5d6ff",
        bordercolor=colors["function"],
    )
    style.map("Function.TButton", background=[("active", "#383246")])
    style.configure(
        "Danger.TButton",
        background=colors["danger"],
        foreground=colors["pink"],
        bordercolor=colors["danger"],
    )
    style.map("Danger.TButton", background=[("active", "#4b2737")])
    style.configure(
        "Equal.TButton",
        background=colors["cyan"],
        foreground="#081012",
        bordercolor=colors["cyan"],
        font=("Segoe UI", 12, "bold"),
    )
    style.map("Equal.TButton", background=[("active", colors["lime"])])

    main_frame = ttk.Frame(root, padding=16, style="App.TFrame")
    main_frame.grid(row=0, column=0, sticky="nsew")

    header = ttk.Frame(main_frame, style="App.TFrame")
    header.grid(row=0, column=0, columnspan=5, sticky="ew", pady=(0, 12))
    ttk.Label(header, text="NEON CALC", style="Title.TLabel").grid(row=0, column=0, sticky="w")
    ttk.Label(header, text="Enter = calculate   Esc = clear", style="Hint.TLabel").grid(
        row=1, column=0, sticky="w", pady=(2, 0)
    )

    display_frame = ttk.Frame(main_frame, padding=2, style="Panel.TFrame")
    display_frame.grid(row=1, column=0, columnspan=5, sticky="ew", pady=(0, 10))

    entry = ttk.Entry(
        display_frame,
        textvariable=expression_var,
        justify="right",
        width=30,
        style="Display.TEntry",
    )
    entry.grid(row=0, column=0, sticky="ew")
    entry.focus()

    result_label = ttk.Label(main_frame, textvariable=result_var, anchor="e", style="Result.TLabel")
    result_label.grid(row=2, column=0, columnspan=5, sticky="ew", pady=(0, 14))

    for column_index in range(5):
        main_frame.columnconfigure(column_index, minsize=72)

    def append_text(text: str) -> None:
        entry.insert(tk.INSERT, text)
        entry.focus()

    def clear() -> None:
        expression_var.set("")
        result_var.set("System ready")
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
    operator_labels = {"/", "*", "**", "-", "+", "%", "//", "(", ")"}
    function_labels = {"sqrt(", "sin(", "cos(", "log(", "tan(", "pi", "e"}

    def button_style(label: str) -> str:
        if label in operator_labels:
            return "Operator.TButton"
        if label in function_labels:
            return "Function.TButton"
        return "Key.TButton"

    for row_index, row in enumerate(buttons, start=3):
        for column_index, label in enumerate(row):
            button = ttk.Button(
                main_frame,
                text=label,
                command=partial(append_text, label),
                width=8,
                style=button_style(label),
            )
            button.grid(row=row_index, column=column_index, padx=3, pady=3, sticky="nsew")

    ttk.Button(main_frame, text="Clear", command=clear, width=8, style="Danger.TButton").grid(
        row=8, column=0, padx=3, pady=(10, 3), sticky="nsew"
    )
    ttk.Button(main_frame, text="Back", command=backspace, width=8, style="Danger.TButton").grid(
        row=8, column=1, padx=3, pady=(10, 3), sticky="nsew"
    )
    ttk.Button(main_frame, text="//", command=partial(append_text, "//"), width=8, style="Operator.TButton").grid(
        row=8, column=2, padx=3, pady=(10, 3), sticky="nsew"
    )
    ttk.Button(main_frame, text="tan(", command=partial(append_text, "tan("), width=8, style="Function.TButton").grid(
        row=8, column=3, padx=3, pady=(10, 3), sticky="nsew"
    )
    ttk.Button(main_frame, text="=", command=calculate, width=8, style="Equal.TButton").grid(
        row=8, column=4, padx=3, pady=(10, 3), sticky="nsew"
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
