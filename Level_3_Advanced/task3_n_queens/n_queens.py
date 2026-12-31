import argparse
import tkinter as tk

BOARD_PX = 384
MAX_GUI_N = 12

COLORS: dict[str, str] = {
    "bg": "#1E1E2E",
    "card_bg": "#181825",
    "input_bg": "#2A2B3D",
    "cell_light": "#2E3047",
    "cell_dark": "#181825",
    "queen_bg": "#3B82F6",
    "text": "#F8FAFC",
    "muted": "#94A3B8",
    "primary": "#3B82F6",
    "primary_hover": "#2563EB",
    "secondary": "#36384E",
    "secondary_hover": "#454863",
    "success": "#10B981",
    "warning": "#F59E0B",
    "error": "#F87171",
}

def create_board(n: int) -> list[list[str]]:
    if n < 1:
        raise ValueError("Board size N must be a positive integer.")
    return [["." for _ in range(n)] for _ in range(n)]

def is_safe(board: list[list[str]], row: int, col: int) -> bool:
    n = len(board)
    for r in range(row):
        if board[r][col] == "Q":
            return False
    for r, c in zip(range(row - 1, -1, -1), range(col - 1, -1, -1)):
        if board[r][c] == "Q":
            return False
    for r, c in zip(range(row - 1, -1, -1), range(col + 1, n)):
        if board[r][c] == "Q":
            return False
    return True

def solve_n_queens(n: int) -> list[list[list[str]]]:
    board = create_board(n)
    solutions: list[list[list[str]]] = []
    cols: set[int] = set()
    diag_left: set[int] = set()
    diag_right: set[int] = set()

    def backtrack(row: int) -> None:
        if row == n:
            solutions.append([line[:] for line in board])
            return
        for col in range(n):
            if col in cols or (row - col) in diag_left or (row + col) in diag_right:
                continue
            board[row][col] = "Q"
            cols.add(col)
            diag_left.add(row - col)
            diag_right.add(row + col)
            backtrack(row + 1)
            board[row][col] = "."
            cols.remove(col)
            diag_left.remove(row - col)
            diag_right.remove(row + col)

    backtrack(0)
    return solutions

def format_board(board: list[list[str]]) -> str:
    return "\n".join(" ".join(row) for row in board)

class NQueensApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Codveda — N-Queens Solver")
        self.geometry("460x660")
        self.resizable(False, False)
        self.configure(bg=COLORS["bg"])
        self.n_var = tk.StringVar(value="8")
        self.status_var = tk.StringVar()
        self.solutions: list[list[list[str]]] = []
        self.current_index = 0
        self.board_n = 8
        self._build_ui()
        self.solve()

    def _make_button(
        self,
        parent: tk.Widget,
        text: str,
        command,
        bg: str,
        hover: str,
        padx: int = 12,
        pady: int = 8,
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
            font=("Segoe UI", 10, "bold"),
            cursor="hand2",
            padx=padx,
            pady=pady,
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
            text="N-Queens Backtracking Solver",
            bg=COLORS["bg"],
            fg=COLORS["text"],
            font=("Segoe UI", 19, "bold"),
            anchor="w",
        ).pack(fill="x", padx=20, pady=(0, 12))
        ctrl_row = tk.Frame(self, bg=COLORS["bg"])
        ctrl_row.pack(fill="x", padx=20, pady=(0, 12))
        tk.Label(
            ctrl_row,
            text="Board Size (N):",
            bg=COLORS["bg"],
            fg=COLORS["text"],
            font=("Segoe UI", 11, "bold"),
        ).pack(side="left", padx=(0, 8))
        self.n_entry = tk.Entry(
            ctrl_row,
            textvariable=self.n_var,
            width=6,
            bg=COLORS["input_bg"],
            fg=COLORS["text"],
            insertbackground=COLORS["text"],
            bd=0,
            highlightthickness=2,
            highlightbackground=COLORS["secondary"],
            highlightcolor=COLORS["primary"],
            font=("Segoe UI", 12, "bold"),
            justify="center",
        )
        self.n_entry.pack(side="left", ipady=6, padx=(0, 10))
        self._make_button(
            ctrl_row,
            "Solve",
            self.solve,
            COLORS["primary"],
            COLORS["primary_hover"],
        ).pack(side="left", fill="x", expand=True)
        board_frame = tk.Frame(self, bg=COLORS["card_bg"], padx=18, pady=18)
        board_frame.pack(padx=20, pady=(0, 12))
        self.canvas = tk.Canvas(
            board_frame,
            width=BOARD_PX,
            height=BOARD_PX,
            bg=COLORS["card_bg"],
            highlightthickness=0,
        )
        self.canvas.pack()
        self.status_label = tk.Label(
            self,
            textvariable=self.status_var,
            bg=COLORS["card_bg"],
            fg=COLORS["muted"],
            font=("Segoe UI", 10, "bold"),
            anchor="w",
            padx=14,
            pady=10,
            wraplength=390,
            justify="left",
        )
        self.status_label.pack(fill="x", padx=20, pady=(0, 12))
        nav_row = tk.Frame(self, bg=COLORS["bg"])
        nav_row.pack(fill="x", padx=20, pady=(0, 18))
        self.prev_btn = self._make_button(
            nav_row,
            "◀ Prev",
            lambda: self.step_solution(-1),
            COLORS["secondary"],
            COLORS["secondary_hover"],
        )
        self.next_btn = self._make_button(
            nav_row,
            "Next ▶",
            lambda: self.step_solution(1),
            COLORS["secondary"],
            COLORS["secondary_hover"],
        )
        exit_btn = self._make_button(
            nav_row,
            "Exit",
            self.destroy,
            COLORS["secondary"],
            COLORS["secondary_hover"],
        )
        for idx, btn in enumerate([self.prev_btn, self.next_btn, exit_btn]):
            nav_row.columnconfigure(idx, weight=1)
            pad_left = 0 if idx == 0 else 5
            pad_right = 0 if idx == 2 else 5
            btn.grid(row=0, column=idx, sticky="ew", padx=(pad_left, pad_right))
        self.bind("<Return>", lambda _e: self.solve())
        self.bind("<Escape>", lambda _e: self.destroy())

    def _set_status(self, message: str, color: str) -> None:
        self.status_var.set(message)
        self.status_label.configure(fg=color)

    def _draw_board(self, board: list[list[str]]) -> None:
        self.canvas.delete("all")
        n = len(board)
        cell = BOARD_PX / n
        font_size = max(10, int(cell * 0.55))
        for r in range(n):
            for c in range(n):
                x1, y1 = c * cell, r * cell
                x2, y2 = x1 + cell, y1 + cell
                has_queen = board[r][c] == "Q"
                fill = (
                    COLORS["queen_bg"]
                    if has_queen
                    else (COLORS["cell_light"] if (r + c) % 2 == 0 else COLORS["cell_dark"])
                )
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=fill, outline=COLORS["bg"])
                if has_queen:
                    self.canvas.create_text(
                        (x1 + x2) / 2,
                        (y1 + y2) / 2,
                        text="♛",
                        fill=COLORS["text"],
                        font=("Segoe UI Symbol", font_size, "bold"),
                    )

    def _refresh_view(self) -> None:
        if not self.solutions:
            self._draw_board(create_board(self.board_n))
            self.prev_btn.configure(state="disabled")
            self.next_btn.configure(state="disabled")
            self._set_status(
                f"No valid solutions exist for N = {self.board_n}.",
                COLORS["warning"],
            )
            return
        total = len(self.solutions)
        self._draw_board(self.solutions[self.current_index])
        nav_state = "normal" if total > 1 else "disabled"
        self.prev_btn.configure(state=nav_state)
        self.next_btn.configure(state=nav_state)
        self._set_status(
            f"Solution {self.current_index + 1} of {total} (N = {self.board_n})",
            COLORS["success"],
        )

    def solve(self) -> None:
        raw = self.n_var.get().strip()
        try:
            n = int(raw)
        except ValueError:
            self._set_status("Error: Enter a valid positive integer for N.", COLORS["error"])
            return
        if not (1 <= n <= MAX_GUI_N):
            self._set_status(
                f"Error: Enter N between 1 and {MAX_GUI_N} for instant GUI solving.",
                COLORS["error"],
            )
            return
        self.board_n = n
        self.solutions = solve_n_queens(n)
        self.current_index = 0
        self._refresh_view()

    def step_solution(self, delta: int) -> None:
        if not self.solutions:
            return
        self.current_index = (self.current_index + delta) % len(self.solutions)
        self._refresh_view()

def _prompt_board_size() -> int:
    while True:
        raw = input("Enter chessboard size N (positive integer): ").strip()
        try:
            n = int(raw)
            if n < 1:
                raise ValueError
            return n
        except ValueError:
            print("Invalid input. Please enter a positive integer (e.g., 4 or 8).")

def run_cli(n: int | None = None) -> None:
    print("=== N-Queens Backtracking Solver ===")
    try:
        size = _prompt_board_size() if n is None else n
        solutions = solve_n_queens(size)
    except ValueError as err:
        print(f"Error: {err}")
        return
    if not solutions:
        print(f"\nNo valid solutions exist for N = {size}.")
        return
    print(f"\nFound {len(solutions)} solution(s) for N = {size}:\n")
    print(format_board(solutions[0]))
    if len(solutions) > 1:
        print(f"\n(Showing solution 1 of {len(solutions)}.)")

def main() -> None:
    parser = argparse.ArgumentParser(description="Codveda N-Queens Backtracking Solver")
    parser.add_argument("--cli", action="store_true", help="Run in command-line mode")
    parser.add_argument("--n", type=int, default=None, help="Board size N for CLI mode")
    args = parser.parse_args()
    if args.cli:
        run_cli(args.n)
    else:
        app = NQueensApp()
        app.mainloop()

if __name__ == "__main__":
    main()
