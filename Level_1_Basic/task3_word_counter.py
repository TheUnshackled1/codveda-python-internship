from pathlib import Path
import tkinter as tk
from tkinter import filedialog

DEFAULT_SAMPLE = Path(__file__).with_name("sample.txt")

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
    "error": "#F87171",
}

STAT_FIELDS: list[tuple[str, str]] = [
    ("words", "Words"),
    ("lines", "Lines"),
    ("chars", "Characters"),
]

def default_path_label() -> str:
    try:
        return str(DEFAULT_SAMPLE.relative_to(Path.cwd()))
    except ValueError:
        return str(DEFAULT_SAMPLE)

def read_text_file(file_path: str) -> str:
    path = Path(file_path)
    return path.read_text(encoding="utf-8")

def analyze_text(content: str) -> dict[str, int]:
    words = content.split()
    lines = len(content.splitlines()) if content else 0
    return {"words": len(words), "lines": lines, "chars": len(content)}

class WordCounterApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Codveda — Word Counter")
        self.geometry("560x560")
        self.resizable(False, False)
        self.configure(bg=COLORS["bg"])
        self.path_var = tk.StringVar(value=default_path_label())
        self.status_var = tk.StringVar(value="Select a text file or use sample.txt to count words.")
        self.stat_vars = {key: tk.StringVar(value="0") for key, _ in STAT_FIELDS}
        self._build_ui()

    def _make_button(
        self,
        parent: tk.Widget,
        text: str,
        command,
        bg: str,
        hover: str,
        font_size: int = 11,
        padx: int = 14,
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
            bd=0,
            highlightthickness=0,
            font=("Segoe UI", font_size, "bold"),
            cursor="hand2",
            padx=padx,
            pady=pady,
        )
        btn.bind("<Enter>", lambda _e: btn.configure(bg=hover))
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
            text="Word Counter",
            bg=COLORS["bg"],
            fg=COLORS["text"],
            font=("Segoe UI", 20, "bold"),
            anchor="w",
        ).pack(fill="x", padx=20, pady=(0, 12))
        path_row = tk.Frame(self, bg=COLORS["bg"])
        path_row.pack(fill="x", padx=20, pady=(0, 12))
        path_row.columnconfigure(0, weight=1)
        self.path_entry = tk.Entry(
            path_row,
            textvariable=self.path_var,
            bg=COLORS["input_bg"],
            fg=COLORS["text"],
            insertbackground=COLORS["text"],
            bd=0,
            highlightthickness=2,
            highlightbackground=COLORS["secondary"],
            highlightcolor=COLORS["primary"],
            font=("Segoe UI", 11),
        )
        self.path_entry.grid(row=0, column=0, sticky="nsew", ipady=7, padx=(0, 8))
        self._make_button(
            path_row,
            "Browse",
            self.browse_file,
            COLORS["secondary"],
            COLORS["secondary_hover"],
        ).grid(row=0, column=1, sticky="nsew", padx=(0, 8))
        self._make_button(
            path_row,
            "Count Words",
            self.count_file_words,
            COLORS["primary"],
            COLORS["primary_hover"],
        ).grid(row=0, column=2, sticky="nsew")
        stats_row = tk.Frame(self, bg=COLORS["bg"])
        stats_row.pack(fill="x", padx=20, pady=(0, 12))
        for idx, (key, label) in enumerate(STAT_FIELDS):
            stats_row.columnconfigure(idx, weight=1)
            pad_left = 0 if idx == 0 else 5
            pad_right = 0 if idx == len(STAT_FIELDS) - 1 else 5
            card = tk.Frame(stats_row, bg=COLORS["card_bg"], padx=12, pady=12)
            card.grid(row=0, column=idx, sticky="nsew", padx=(pad_left, pad_right))
            tk.Label(
                card,
                text=label.upper(),
                bg=COLORS["card_bg"],
                fg=COLORS["muted"],
                font=("Segoe UI", 9, "bold"),
            ).pack()
            tk.Label(
                card,
                textvariable=self.stat_vars[key],
                bg=COLORS["card_bg"],
                fg=COLORS["primary"] if key == "words" else COLORS["text"],
                font=("Segoe UI", 22, "bold"),
            ).pack(pady=(4, 0))
        self.status_label = tk.Label(
            self,
            textvariable=self.status_var,
            bg=COLORS["card_bg"],
            fg=COLORS["muted"],
            font=("Segoe UI", 10, "bold"),
            anchor="w",
            padx=14,
            pady=10,
            wraplength=490,
            justify="left",
        )
        self.status_label.pack(fill="x", padx=20, pady=(0, 12))
        preview_frame = tk.Frame(self, bg=COLORS["card_bg"], padx=12, pady=12)
        preview_frame.pack(fill="both", expand=True, padx=20, pady=(0, 14))
        tk.Label(
            preview_frame,
            text="FILE CONTENT PREVIEW",
            bg=COLORS["card_bg"],
            fg=COLORS["muted"],
            font=("Segoe UI", 9, "bold"),
            anchor="w",
        ).pack(fill="x", pady=(0, 6))
        self.preview_text = tk.Text(
            preview_frame,
            bg=COLORS["card_bg"],
            fg=COLORS["text"],
            bd=0,
            highlightthickness=0,
            font=("Consolas", 10),
            wrap="word",
            state="disabled",
            height=8,
        )
        self.preview_text.pack(fill="both", expand=True)
        footer = tk.Frame(self, bg=COLORS["bg"])
        footer.pack(fill="x", padx=20, pady=(0, 18))
        for idx, (text, cmd) in enumerate([
            ("Load sample.txt", self.load_sample),
            ("Clear", self.clear_all),
            ("Exit", self.destroy),
        ]):
            footer.columnconfigure(idx, weight=1)
            pad_left = 0 if idx == 0 else 5
            pad_right = 0 if idx == 2 else 5
            self._make_button(
                footer,
                text,
                cmd,
                COLORS["secondary"],
                COLORS["secondary_hover"],
            ).grid(row=0, column=idx, sticky="ew", padx=(pad_left, pad_right))
        self.bind("<Return>", lambda _e: self.count_file_words())
        self.bind("<Escape>", lambda _e: self.destroy())

    def _set_preview(self, text: str) -> None:
        self.preview_text.configure(state="normal")
        self.preview_text.delete("1.0", tk.END)
        self.preview_text.insert("1.0", text)
        self.preview_text.configure(state="disabled")

    def _set_status(self, message: str, color: str) -> None:
        self.status_var.set(message)
        self.status_label.configure(fg=color)

    def _reset_stats(self) -> None:
        for var in self.stat_vars.values():
            var.set("0")

    def browse_file(self) -> None:
        chosen = filedialog.askopenfilename(
            title="Select a Text File",
            filetypes=[("Text Files", "*.txt"), ("Markdown Files", "*.md"), ("All Files", "*.*")],
        )
        if chosen:
            self.path_var.set(chosen)
            self.count_file_words()

    def load_sample(self) -> None:
        self.path_var.set(default_path_label())
        self.count_file_words()

    def clear_all(self) -> None:
        self.path_var.set("")
        self._reset_stats()
        self._set_preview("")
        self._set_status("Select a text file or use sample.txt to count words.", COLORS["muted"])

    def count_file_words(self) -> None:
        raw_path = self.path_var.get().strip()
        if not raw_path:
            self._reset_stats()
            self._set_preview("")
            self._set_status("Error: Please enter a valid file path.", COLORS["error"])
            return
        try:
            content = read_text_file(raw_path)
        except FileNotFoundError:
            self._reset_stats()
            self._set_preview("")
            self._set_status(
                f"FileNotFoundError: '{raw_path}' was not found.",
                COLORS["error"],
            )
            return
        except (IsADirectoryError, PermissionError, UnicodeDecodeError, OSError) as err:
            self._reset_stats()
            self._set_preview("")
            self._set_status(f"Error reading file: {err}", COLORS["error"])
            return
        stats = analyze_text(content)
        for key, var in self.stat_vars.items():
            var.set(str(stats[key]))
        self._set_preview(content)
        file_name = Path(raw_path).name
        self._set_status(
            f"Success: '{file_name}' loaded — {stats['words']} words counted.",
            COLORS["success"],
        )

def main() -> None:
    app = WordCounterApp()
    app.mainloop()

if __name__ == "__main__":
    main()
