import tkinter as tk
from typing import Callable

def add(a: float, b: float) -> float:
    return a + b

def subtract(a: float, b: float) -> float:
    return a - b

def multiply(a: float, b: float) -> float:
    return a * b

def divide(a: float, b: float) -> float:
    if b == 0:
        raise ZeroDivisionError("Cannot divide by zero")
    return a / b

OPERATIONS: dict[str, Callable[[float, float], float]] = {
    "+": add,
    "-": subtract,
    "*": multiply,
    "/": divide,
}

DISPLAY_SYMBOLS: dict[str, str] = {
    "+": "+",
    "-": "−",
    "*": "×",
    "/": "÷",
}

COLORS: dict[str, str] = {
    "bg": "#1E1E2E",
    "display_bg": "#181825",
    "text": "#F8FAFC",
    "muted": "#94A3B8",
    "error": "#F87171",
    "num_bg": "#2A2B3D",
    "num_hover": "#383A52",
    "util_bg": "#36384E",
    "util_hover": "#454863",
    "op_bg": "#3B82F6",
    "op_hover": "#2563EB",
    "eq_bg": "#10B981",
    "eq_hover": "#059669",
}

BUTTON_LAYOUT: list[list[tuple[str, str, str, int]]] = [
    [("C", "C", "util", 1), ("⌫", "BACK", "util", 1), ("±", "SIGN", "util", 1), ("÷", "/", "op", 1)],
    [("7", "7", "num", 1), ("8", "8", "num", 1), ("9", "9", "num", 1), ("×", "*", "op", 1)],
    [("4", "4", "num", 1), ("5", "5", "num", 1), ("6", "6", "num", 1), ("−", "-", "op", 1)],
    [("1", "1", "num", 1), ("2", "2", "num", 1), ("3", "3", "num", 1), ("+", "+", "op", 1)],
    [("0", "0", "num", 2), (".", ".", "num", 1), ("=", "=", "eq", 1)],
]

def format_number(value: float) -> str:
    if value == 0:
        return "0"
    if value.is_integer():
        return str(int(value))
    return f"{value:.10g}"

class CalculatorApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Codveda — Simple Calculator")
        self.geometry("360x540")
        self.resizable(False, False)
        self.configure(bg=COLORS["bg"])
        self.current_input = "0"
        self.first_number: float | None = None
        self.operator: str | None = None
        self.reset_next = False
        self.error_state = False
        self.expression_var = tk.StringVar(value="")
        self.display_var = tk.StringVar(value="0")
        self._build_ui()
        self._bind_keys()

    def _build_ui(self) -> None:
        header = tk.Label(
            self,
            text="CODVEDA • PYTHON INTERNSHIP",
            bg=COLORS["bg"],
            fg=COLORS["muted"],
            font=("Segoe UI", 9, "bold"),
            anchor="w",
        )
        header.pack(fill="x", padx=18, pady=(14, 6))
        display_frame = tk.Frame(self, bg=COLORS["display_bg"], padx=16, pady=16)
        display_frame.pack(fill="x", padx=16, pady=(0, 14))
        expr_label = tk.Label(
            display_frame,
            textvariable=self.expression_var,
            bg=COLORS["display_bg"],
            fg=COLORS["muted"],
            font=("Segoe UI", 12),
            anchor="e",
        )
        expr_label.pack(fill="x")
        self.result_label = tk.Label(
            display_frame,
            textvariable=self.display_var,
            bg=COLORS["display_bg"],
            fg=COLORS["text"],
            font=("Segoe UI", 30, "bold"),
            anchor="e",
        )
        self.result_label.pack(fill="x", pady=(6, 0))
        keypad = tk.Frame(self, bg=COLORS["bg"])
        keypad.pack(fill="both", expand=True, padx=16, pady=(0, 16))
        for r, row in enumerate(BUTTON_LAYOUT):
            keypad.rowconfigure(r, weight=1)
            col_idx = 0
            for label, action, kind, span in row:
                keypad.columnconfigure(col_idx, weight=1)
                self._create_button(keypad, label, action, kind, r, col_idx, span)
                col_idx += span

    def _create_button(
        self,
        parent: tk.Frame,
        label: str,
        action: str,
        kind: str,
        row: int,
        col: int,
        colspan: int,
    ) -> None:
        bg = COLORS[f"{kind}_bg"]
        hover = COLORS[f"{kind}_hover"]
        btn = tk.Button(
            parent,
            text=label,
            command=lambda a=action: self.handle_action(a),
            bg=bg,
            fg=COLORS["text"],
            activebackground=hover,
            activeforeground=COLORS["text"],
            bd=0,
            highlightthickness=0,
            font=("Segoe UI", 16, "bold"),
            cursor="hand2",
        )
        btn.grid(row=row, column=col, columnspan=colspan, sticky="nsew", padx=4, pady=4)
        btn.bind("<Enter>", lambda _e, b=btn, c=hover: b.configure(bg=c))
        btn.bind("<Leave>", lambda _e, b=btn, c=bg: b.configure(bg=c))

    def _bind_keys(self) -> None:
        key_actions = {key: key for key in "0123456789.+-*/"}
        key_actions.update({
            "<Return>": "=",
            "<KP_Enter>": "=",
            "=": "=",
            "<BackSpace>": "BACK",
            "<Escape>": "C",
            "c": "C",
            "C": "C",
        })
        for key, action in key_actions.items():
            self.bind(key, lambda _e, a=action: self.handle_action(a))

    def _refresh_display(self) -> None:
        if self.error_state:
            self.result_label.configure(fg=COLORS["error"], font=("Segoe UI", 17, "bold"))
        else:
            size = 30 if len(self.current_input) <= 11 else 22
            self.result_label.configure(fg=COLORS["text"], font=("Segoe UI", size, "bold"))
        self.display_var.set(self.current_input)

    def handle_action(self, action: str) -> None:
        if action == "C":
            self.clear()
        elif action == "BACK":
            self.backspace()
        elif action == "SIGN":
            self.toggle_sign()
        elif action in OPERATIONS:
            self.select_operator(action)
        elif action == "=":
            self.calculate()
        else:
            self.append_digit(action)

    def clear(self) -> None:
        self.current_input = "0"
        self.first_number = None
        self.operator = None
        self.reset_next = False
        self.error_state = False
        self.expression_var.set("")
        self._refresh_display()

    def backspace(self) -> None:
        if self.error_state or self.reset_next:
            self.clear()
            return
        if len(self.current_input) <= 1 or (len(self.current_input) == 2 and self.current_input.startswith("-")):
            self.current_input = "0"
        else:
            self.current_input = self.current_input[:-1]
        self._refresh_display()

    def toggle_sign(self) -> None:
        if self.error_state or self.current_input == "0":
            return
        if self.current_input.startswith("-"):
            self.current_input = self.current_input[1:]
        else:
            self.current_input = f"-{self.current_input}"
        self._refresh_display()

    def append_digit(self, char: str) -> None:
        if self.error_state:
            self.clear()
        if self.reset_next:
            self.current_input = "0." if char == "." else char
            self.reset_next = False
            self._refresh_display()
            return
        if char == ".":
            if "." not in self.current_input:
                self.current_input += "."
        elif self.current_input == "0":
            self.current_input = char
        else:
            self.current_input += char
        self._refresh_display()

    def select_operator(self, op: str) -> None:
        if self.error_state:
            self.clear()
            return
        if self.first_number is not None and self.operator is not None and not self.reset_next:
            self.calculate()
            if self.error_state:
                return
        self.first_number = float(self.current_input)
        self.operator = op
        self.reset_next = True
        self.expression_var.set(f"{format_number(self.first_number)} {DISPLAY_SYMBOLS[op]}")

    def calculate(self) -> None:
        if self.error_state or self.first_number is None or self.operator is None:
            return
        second_number = float(self.current_input)
        op_symbol = DISPLAY_SYMBOLS[self.operator]
        self.expression_var.set(
            f"{format_number(self.first_number)} {op_symbol} {format_number(second_number)} ="
        )
        try:
            result = OPERATIONS[self.operator](self.first_number, second_number)
            self.current_input = format_number(result)
            self.first_number = None
            self.operator = None
            self.reset_next = True
        except ZeroDivisionError as err:
            self.current_input = str(err)
            self.first_number = None
            self.operator = None
            self.reset_next = True
            self.error_state = True
        self._refresh_display()

def main() -> None:
    app = CalculatorApp()
    app.mainloop()

if __name__ == "__main__":
    main()
