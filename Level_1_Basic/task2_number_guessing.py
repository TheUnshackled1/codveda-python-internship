import random
import tkinter as tk

MIN_NUMBER = 1
MAX_NUMBER = 100
MAX_ATTEMPTS = 10

COLORS: dict[str, str] = {
    "bg": "#1E1E2E",
    "card_bg": "#181825",
    "input_bg": "#2A2B3D",
    "text": "#F8FAFC",
    "muted": "#94A3B8",
    "primary": "#3B82F6",
    "primary_hover": "#2563EB",
    "secondary": "#36384E",
    "secondary_hover": "#454863",
    "success": "#10B981",
    "warning": "#F59E0B",
    "info": "#38BDF8",
    "error": "#F87171",
}

FEEDBACK_MAP: dict[str, tuple[str, str, str]] = {
    "low": ("Too low! Try a higher number.", COLORS["info"], "↑"),
    "high": ("Too high! Try a lower number.", COLORS["warning"], "↓"),
    "correct": ("Correct!", COLORS["success"], "✓"),
}

def generate_secret() -> int:
    return random.randint(MIN_NUMBER, MAX_NUMBER)

def evaluate_guess(guess: int, secret: int) -> str:
    if guess < secret:
        return "low"
    if guess > secret:
        return "high"
    return "correct"

class NumberGuessingApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Codveda — Number Guessing Game")
        self.geometry("440x510")
        self.resizable(False, False)
        self.configure(bg=COLORS["bg"])
        self.secret = generate_secret()
        self.attempts_left = MAX_ATTEMPTS
        self.game_over = False
        self.history: list[str] = []
        self.feedback_var = tk.StringVar()
        self.attempts_var = tk.StringVar()
        self.history_var = tk.StringVar()
        self.guess_var = tk.StringVar()
        self._build_ui()
        self.new_game()

    def _make_button(
        self,
        parent: tk.Widget,
        text: str,
        command,
        bg: str,
        hover: str,
        font_size: int = 12,
    ) -> tk.Button:
        btn = tk.Button(
            parent,
            text=text,
            command=command,
            bg=bg,
            fg=COLORS["text"],
            activebackground=hover,
            activeforeground=COLORS["text"],
            disabledforeground=COLORS["muted"],
            bd=0,
            highlightthickness=0,
            font=("Segoe UI", font_size, "bold"),
            cursor="hand2",
            padx=14,
            pady=10,
        )
        btn.bind("<Enter>", lambda _e: btn.configure(bg=hover) if btn["state"] == "normal" else None)
        btn.bind("<Leave>", lambda _e: btn.configure(bg=bg))
        return btn

    def _build_ui(self) -> None:
        tk.Label(
            self,
            text="CODVEDA • PYTHON INTERNSHIP",
            bg=COLORS["bg"],
            fg=COLORS["muted"],
            font=("Segoe UI", 9, "bold"),
            anchor="w",
        ).pack(fill="x", padx=20, pady=(16, 2))
        tk.Label(
            self,
            text="Number Guessing Game",
            bg=COLORS["bg"],
            fg=COLORS["text"],
            font=("Segoe UI", 20, "bold"),
            anchor="w",
        ).pack(fill="x", padx=20, pady=(0, 12))
        card = tk.Frame(self, bg=COLORS["card_bg"], padx=18, pady=18)
        card.pack(fill="x", padx=20, pady=(0, 16))
        tk.Label(
            card,
            textvariable=self.attempts_var,
            bg=COLORS["card_bg"],
            fg=COLORS["muted"],
            font=("Segoe UI", 11, "bold"),
            anchor="w",
        ).pack(fill="x")
        self.feedback_label = tk.Label(
            card,
            textvariable=self.feedback_var,
            bg=COLORS["card_bg"],
            fg=COLORS["text"],
            font=("Segoe UI", 15, "bold"),
            anchor="w",
            wraplength=340,
            justify="left",
        )
        self.feedback_label.pack(fill="x", pady=(10, 8))
        tk.Label(
            card,
            textvariable=self.history_var,
            bg=COLORS["card_bg"],
            fg=COLORS["muted"],
            font=("Segoe UI", 10),
            anchor="w",
            wraplength=340,
            justify="left",
        ).pack(fill="x")
        input_row = tk.Frame(self, bg=COLORS["bg"])
        input_row.pack(fill="x", padx=20, pady=(0, 14))
        input_row.columnconfigure(0, weight=1)
        self.entry = tk.Entry(
            input_row,
            textvariable=self.guess_var,
            bg=COLORS["input_bg"],
            fg=COLORS["text"],
            insertbackground=COLORS["text"],
            disabledbackground=COLORS["card_bg"],
            disabledforeground=COLORS["muted"],
            bd=0,
            highlightthickness=2,
            highlightbackground=COLORS["secondary"],
            highlightcolor=COLORS["primary"],
            font=("Segoe UI", 16, "bold"),
            justify="center",
        )
        self.entry.grid(row=0, column=0, sticky="nsew", ipady=8, padx=(0, 10))
        self.guess_btn = self._make_button(
            input_row,
            "Guess",
            self.submit_guess,
            COLORS["primary"],
            COLORS["primary_hover"],
            font_size=13,
        )
        self.guess_btn.grid(row=0, column=1, sticky="nsew")
        footer = tk.Frame(self, bg=COLORS["bg"])
        footer.pack(fill="x", padx=20, pady=(4, 20))
        footer.columnconfigure(0, weight=1)
        footer.columnconfigure(1, weight=1)
        self.new_game_btn = self._make_button(
            footer,
            "New Game",
            self.new_game,
            COLORS["secondary"],
            COLORS["secondary_hover"],
        )
        self.new_game_btn.grid(row=0, column=0, sticky="ew", padx=(0, 6))
        self.exit_btn = self._make_button(
            footer,
            "Exit",
            self.destroy,
            COLORS["secondary"],
            COLORS["secondary_hover"],
        )
        self.exit_btn.grid(row=0, column=1, sticky="ew", padx=(6, 0))
        self.bind("<Return>", lambda _e: self.submit_guess())
        self.bind("<KP_Enter>", lambda _e: self.submit_guess())
        self.bind("<Escape>", lambda _e: self.destroy())

    def _update_status(self, message: str, color: str) -> None:
        self.feedback_var.set(message)
        self.feedback_label.configure(fg=color)
        self.attempts_var.set(f"Attempts left: {self.attempts_left} / {MAX_ATTEMPTS}")
        history_text = ", ".join(self.history) if self.history else "None yet"
        self.history_var.set(f"Previous guesses: {history_text}")

    def _set_input_enabled(self, enabled: bool) -> None:
        state = "normal" if enabled else "disabled"
        self.entry.configure(state=state)
        self.guess_btn.configure(state=state)

    def new_game(self) -> None:
        self.secret = generate_secret()
        self.attempts_left = MAX_ATTEMPTS
        self.game_over = False
        self.history.clear()
        self.guess_var.set("")
        self._set_input_enabled(True)
        self._update_status(
            f"Guess a number between {MIN_NUMBER} and {MAX_NUMBER}.",
            COLORS["text"],
        )
        self.entry.focus_set()

    def submit_guess(self) -> None:
        if self.game_over:
            return
        raw = self.guess_var.get().strip()
        self.guess_var.set("")
        try:
            guess = int(raw)
        except ValueError:
            self._update_status(
                f"Invalid input. Enter a whole number ({MIN_NUMBER}-{MAX_NUMBER}).",
                COLORS["error"],
            )
            return
        if not (MIN_NUMBER <= guess <= MAX_NUMBER):
            self._update_status(
                f"Out of range. Enter a number between {MIN_NUMBER} and {MAX_NUMBER}.",
                COLORS["error"],
            )
            return
        self.attempts_left -= 1
        outcome = evaluate_guess(guess, self.secret)
        message, color, arrow = FEEDBACK_MAP[outcome]
        self.history.append(f"{guess} {arrow}")
        if outcome == "correct":
            used = MAX_ATTEMPTS - self.attempts_left
            self.game_over = True
            self._set_input_enabled(False)
            self._update_status(
                f"Correct! You guessed {self.secret} in {used} attempt(s)!",
                color,
            )
            return
        if self.attempts_left == 0:
            self.game_over = True
            self._set_input_enabled(False)
            self._update_status(
                f"Game Over! No attempts left. The number was {self.secret}.",
                COLORS["error"],
            )
            return
        self._update_status(message, color)

def main() -> None:
    app = NumberGuessingApp()
    app.mainloop()

if __name__ == "__main__":
    main()
