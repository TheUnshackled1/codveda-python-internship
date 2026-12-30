import argparse
from pathlib import Path
import tkinter as tk
from tkinter import filedialog
from typing import Callable
from cryptography.fernet import Fernet, InvalidToken

DEFAULT_KEY_FILE = Path(__file__).with_name("secret.key")
DEFAULT_SAMPLE = Path(__file__).with_name("sample_plain.txt")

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
    "success_hover": "#059669",
    "warning": "#F59E0B",
    "warning_hover": "#D97706",
    "error": "#F87171",
}

def default_path_label(path: Path = DEFAULT_SAMPLE) -> str:
    try:
        return str(path.relative_to(Path.cwd()))
    except ValueError:
        return str(path)

def generate_key(key_path: Path = DEFAULT_KEY_FILE) -> Path:
    key = Fernet.generate_key()
    key_path.write_bytes(key)
    return key_path

def load_fernet(key_path: Path = DEFAULT_KEY_FILE) -> Fernet:
    if not key_path.is_file():
        raise FileNotFoundError(f"Encryption key not found: '{key_path}'. Generate a key first.")
    try:
        return Fernet(key_path.read_bytes().strip())
    except (ValueError, TypeError) as err:
        raise ValueError(f"Invalid Fernet key in '{key_path}'.") from err

def _transform_file(
    input_path: Path,
    output_path: Path,
    key_path: Path,
    encrypt: bool,
) -> Path:
    if not input_path.is_file():
        raise FileNotFoundError(f"Input file not found: '{input_path}'.")
    fernet = load_fernet(key_path)
    raw = input_path.read_bytes()
    transformed = fernet.encrypt(raw) if encrypt else fernet.decrypt(raw)
    output_path.write_bytes(transformed)
    return output_path

def encrypt_file(
    input_path: Path,
    key_path: Path = DEFAULT_KEY_FILE,
    output_path: Path | None = None,
) -> Path:
    target = output_path or input_path.with_suffix(".enc")
    return _transform_file(input_path, target, key_path, encrypt=True)

def decrypt_file(
    input_path: Path,
    key_path: Path = DEFAULT_KEY_FILE,
    output_path: Path | None = None,
) -> Path:
    target = output_path or input_path.with_name(f"{input_path.stem}_decrypted.txt")
    return _transform_file(input_path, target, key_path, encrypt=False)

class EncryptorApp(tk.Tk):
    def __init__(self, key_path: Path = DEFAULT_KEY_FILE) -> None:
        super().__init__()
        self.key_path = key_path
        self.title("Codveda — File Encryption & Decryption")
        self.geometry("600x590")
        self.resizable(False, False)
        self.configure(bg=COLORS["bg"])
        self.path_var = tk.StringVar(value=default_path_label())
        self.key_status_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Generate a key, then encrypt or decrypt a file.")
        self._build_ui()
        self._refresh_key_status()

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
            bd=0,
            highlightthickness=0,
            font=("Segoe UI", 10, "bold"),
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
            text="Fernet File Encryptor",
            bg=COLORS["bg"],
            fg=COLORS["text"],
            font=("Segoe UI", 20, "bold"),
            anchor="w",
        ).pack(fill="x", padx=20)
        self.key_label = tk.Label(
            self,
            textvariable=self.key_status_var,
            bg=COLORS["bg"],
            fg=COLORS["warning"],
            font=("Segoe UI", 10, "bold"),
            anchor="w",
        )
        self.key_label.pack(fill="x", padx=20, pady=(2, 12))
        path_row = tk.Frame(self, bg=COLORS["bg"])
        path_row.pack(fill="x", padx=20, pady=(0, 10))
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
        ).grid(row=0, column=1, sticky="nsew")
        action_row = tk.Frame(self, bg=COLORS["bg"])
        action_row.pack(fill="x", padx=20, pady=(0, 12))
        action_buttons = [
            ("Generate Key", self.handle_generate_key, COLORS["warning"], COLORS["warning_hover"]),
            ("Encrypt File", self.handle_encrypt, COLORS["primary"], COLORS["primary_hover"]),
            ("Decrypt File", self.handle_decrypt, COLORS["success"], COLORS["success_hover"]),
        ]
        for idx, (text, cmd, bg, hover) in enumerate(action_buttons):
            action_row.columnconfigure(idx, weight=1)
            pad_left = 0 if idx == 0 else 5
            pad_right = 0 if idx == len(action_buttons) - 1 else 5
            self._make_button(action_row, text, cmd, bg, hover).grid(
                row=0, column=idx, sticky="ew", padx=(pad_left, pad_right)
            )
        self.status_label = tk.Label(
            self,
            textvariable=self.status_var,
            bg=COLORS["card_bg"],
            fg=COLORS["muted"],
            font=("Segoe UI", 10, "bold"),
            anchor="w",
            padx=14,
            pady=10,
            wraplength=530,
            justify="left",
        )
        self.status_label.pack(fill="x", padx=20, pady=(0, 12))
        preview_card = tk.Frame(self, bg=COLORS["card_bg"], padx=12, pady=12)
        preview_card.pack(fill="both", expand=True, padx=20, pady=(0, 14))
        tk.Label(
            preview_card,
            text="OUTPUT FILE PREVIEW",
            bg=COLORS["card_bg"],
            fg=COLORS["muted"],
            font=("Segoe UI", 9, "bold"),
            anchor="w",
        ).pack(fill="x", pady=(0, 6))
        self.preview_text = tk.Text(
            preview_card,
            bg=COLORS["card_bg"],
            fg=COLORS["text"],
            bd=0,
            highlightthickness=0,
            font=("Consolas", 10),
            wrap="word",
            state="disabled",
            height=9,
        )
        self.preview_text.pack(fill="both", expand=True)
        footer = tk.Frame(self, bg=COLORS["bg"])
        footer.pack(fill="x", padx=20, pady=(0, 18))
        footer_buttons = [
            ("Load Sample", self.load_sample),
            ("Clear", self.clear_all),
            ("Exit", self.destroy),
        ]
        for idx, (text, cmd) in enumerate(footer_buttons):
            footer.columnconfigure(idx, weight=1)
            pad_left = 0 if idx == 0 else 5
            pad_right = 0 if idx == len(footer_buttons) - 1 else 5
            self._make_button(
                footer,
                text,
                cmd,
                COLORS["secondary"],
                COLORS["secondary_hover"],
            ).grid(row=0, column=idx, sticky="ew", padx=(pad_left, pad_right))
        self.bind("<Escape>", lambda _e: self.destroy())

    def _refresh_key_status(self) -> None:
        if self.key_path.is_file():
            self.key_status_var.set(f"Key status: Ready ({self.key_path.name})")
            self.key_label.configure(fg=COLORS["success"])
        else:
            self.key_status_var.set(f"Key status: Missing ({self.key_path.name} not generated)")
            self.key_label.configure(fg=COLORS["warning"])

    def _set_status(self, message: str, color: str) -> None:
        self.status_var.set(message)
        self.status_label.configure(fg=color)

    def _set_preview(self, text: str) -> None:
        self.preview_text.configure(state="normal")
        self.preview_text.delete("1.0", tk.END)
        self.preview_text.insert("1.0", text)
        self.preview_text.configure(state="disabled")

    def browse_file(self) -> None:
        chosen = filedialog.askopenfilename(
            title="Select a File",
            filetypes=[("Text & Encrypted", "*.txt *.enc"), ("All Files", "*.*")],
        )
        if chosen:
            self.path_var.set(chosen)

    def load_sample(self) -> None:
        self.path_var.set(default_path_label())
        if DEFAULT_SAMPLE.is_file():
            self._set_preview(DEFAULT_SAMPLE.read_text(encoding="utf-8", errors="replace"))
            self._set_status(f"Loaded '{DEFAULT_SAMPLE.name}' for testing.", COLORS["muted"])

    def clear_all(self) -> None:
        self.path_var.set("")
        self._set_preview("")
        self._set_status("Generate a key, then encrypt or decrypt a file.", COLORS["muted"])

    def handle_generate_key(self) -> None:
        try:
            key_file = generate_key(self.key_path)
        except OSError as err:
            self._set_status(f"Error generating key: {err}", COLORS["error"])
            return
        self._refresh_key_status()
        self._set_status(f"Generated new Fernet key at '{key_file.name}'.", COLORS["success"])

    def _run_transform(self, func: Callable[[Path, Path], Path], verb: str) -> None:
        raw_path = self.path_var.get().strip()
        if not raw_path:
            self._set_status("Error: Please enter or browse for a file path.", COLORS["error"])
            return
        source = Path(raw_path)
        try:
            output = func(source, self.key_path)
        except FileNotFoundError as err:
            self._set_preview("")
            self._set_status(f"FileNotFoundError: {err}", COLORS["error"])
            return
        except InvalidToken:
            self._set_preview("")
            self._set_status(
                "InvalidToken: Wrong encryption key or file is not valid Fernet ciphertext.",
                COLORS["error"],
            )
            return
        except (ValueError, OSError) as err:
            self._set_preview("")
            self._set_status(f"Error: {err}", COLORS["error"])
            return
        self.path_var.set(default_path_label(output))
        self._set_preview(output.read_text(encoding="utf-8", errors="replace"))
        self._set_status(f"{verb} '{source.name}' -> '{output.name}'.", COLORS["success"])

    def handle_encrypt(self) -> None:
        self._run_transform(encrypt_file, "Encrypted")

    def handle_decrypt(self) -> None:
        self._run_transform(decrypt_file, "Decrypted")

def _prompt_file_path(prompt: str) -> Path:
    raw = input(prompt).strip()
    if not raw:
        raise ValueError("File path cannot be empty.")
    return Path(raw)

def run_cli(key_path: Path = DEFAULT_KEY_FILE) -> None:
    def do_generate() -> None:
        created = generate_key(key_path)
        print(f"Generated new Fernet key: {created}")

    def do_encrypt() -> None:
        target = _prompt_file_path("Enter file path to encrypt: ")
        output = encrypt_file(target, key_path)
        print(f"Encrypted '{target.name}' -> '{output}'")

    def do_decrypt() -> None:
        target = _prompt_file_path("Enter .enc file path to decrypt: ")
        output = decrypt_file(target, key_path)
        print(f"Decrypted '{target.name}' -> '{output}'")

    actions: dict[str, Callable[[], None]] = {
        "1": do_generate,
        "2": do_encrypt,
        "3": do_decrypt,
    }
    print("=== File Encryption & Decryption (Fernet) ===")
    while True:
        print("\n1. Generate Key | 2. Encrypt File | 3. Decrypt File | 4. Exit")
        choice = input("Choose an option (1-4): ").strip()
        if choice == "4":
            print("Goodbye!")
            break
        if choice not in actions:
            print("Invalid choice. Please select 1-4.")
            continue
        try:
            actions[choice]()
        except FileNotFoundError as err:
            print(f"FileNotFoundError: {err}")
        except InvalidToken:
            print("InvalidToken: Wrong key or corrupted/unencrypted file.")
        except (ValueError, OSError) as err:
            print(f"Error: {err}")

def main() -> None:
    parser = argparse.ArgumentParser(description="Codveda Fernet File Encryptor")
    parser.add_argument("--cli", action="store_true", help="Run in 4-option CLI menu mode")
    args = parser.parse_args()
    if args.cli:
        run_cli()
    else:
        app = EncryptorApp()
        app.mainloop()

if __name__ == "__main__":
    main()
