import argparse
import json
from pathlib import Path
import tkinter as tk
from typing import Any

DATA_FILE = Path(__file__).with_name("tasks.json")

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
    "danger": "#EF4444",
    "danger_hover": "#DC2626",
    "error": "#F87171",
}

def load_tasks(data_file: Path = DATA_FILE) -> list[dict[str, Any]]:
    if not data_file.exists():
        return []
    try:
        data = json.loads(data_file.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []

def save_tasks(tasks: list[dict[str, Any]], data_file: Path = DATA_FILE) -> None:
    data_file.write_text(json.dumps(tasks, indent=2), encoding="utf-8")

def find_task(tasks: list[dict[str, Any]], task_id: int) -> dict[str, Any]:
    for task in tasks:
        if task["id"] == task_id:
            return task
    raise KeyError(f"Task #{task_id} does not exist.")

def add_task(tasks: list[dict[str, Any]], title: str, data_file: Path = DATA_FILE) -> dict[str, Any]:
    clean = title.strip()
    if not clean:
        raise ValueError("Task title cannot be empty.")
    next_id = max((task["id"] for task in tasks), default=0) + 1
    task = {"id": next_id, "title": clean, "done": False}
    tasks.append(task)
    save_tasks(tasks, data_file)
    return task

def complete_task(tasks: list[dict[str, Any]], task_id: int, data_file: Path = DATA_FILE) -> dict[str, Any]:
    task = find_task(tasks, task_id)
    task["done"] = True
    save_tasks(tasks, data_file)
    return task

def delete_task(tasks: list[dict[str, Any]], task_id: int, data_file: Path = DATA_FILE) -> dict[str, Any]:
    task = find_task(tasks, task_id)
    tasks.remove(task)
    save_tasks(tasks, data_file)
    return task

class TodoApp(tk.Tk):
    def __init__(self, data_file: Path = DATA_FILE) -> None:
        super().__init__()
        self.data_file = data_file
        self.tasks = load_tasks(self.data_file)
        self.title("Codveda — To-Do List")
        self.geometry("540x560")
        self.resizable(False, False)
        self.configure(bg=COLORS["bg"])
        self.task_var = tk.StringVar()
        self.summary_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Add a task or select one from the list.")
        self._build_ui()
        self._refresh_list()

    def _make_button(
        self,
        parent: tk.Widget,
        text: str,
        command,
        bg: str,
        hover: str,
        padx: int = 14,
        pady: int = 9,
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
            font=("Segoe UI", 11, "bold"),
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
        header_row = tk.Frame(self, bg=COLORS["bg"])
        header_row.pack(fill="x", padx=20, pady=(0, 12))
        tk.Label(
            header_row,
            text="To-Do List Manager",
            bg=COLORS["bg"],
            fg=COLORS["text"],
            font=("Segoe UI", 20, "bold"),
        ).pack(side="left")
        tk.Label(
            header_row,
            textvariable=self.summary_var,
            bg=COLORS["bg"],
            fg=COLORS["muted"],
            font=("Segoe UI", 10, "bold"),
        ).pack(side="right", pady=(6, 0))
        input_row = tk.Frame(self, bg=COLORS["bg"])
        input_row.pack(fill="x", padx=20, pady=(0, 12))
        input_row.columnconfigure(0, weight=1)
        self.entry = tk.Entry(
            input_row,
            textvariable=self.task_var,
            bg=COLORS["input_bg"],
            fg=COLORS["text"],
            insertbackground=COLORS["text"],
            bd=0,
            highlightthickness=2,
            highlightbackground=COLORS["secondary"],
            highlightcolor=COLORS["primary"],
            font=("Segoe UI", 12),
        )
        self.entry.grid(row=0, column=0, sticky="nsew", ipady=7, padx=(0, 8))
        self._make_button(
            input_row,
            "Add Task",
            self.handle_add,
            COLORS["primary"],
            COLORS["primary_hover"],
        ).grid(row=0, column=1, sticky="nsew")
        list_card = tk.Frame(self, bg=COLORS["card_bg"], padx=12, pady=12)
        list_card.pack(fill="both", expand=True, padx=20, pady=(0, 12))
        self.listbox = tk.Listbox(
            list_card,
            bg=COLORS["card_bg"],
            fg=COLORS["text"],
            selectbackground=COLORS["primary"],
            selectforeground=COLORS["text"],
            bd=0,
            highlightthickness=0,
            activestyle="none",
            font=("Consolas", 11),
        )
        self.listbox.pack(fill="both", expand=True)
        self.status_label = tk.Label(
            self,
            textvariable=self.status_var,
            bg=COLORS["card_bg"],
            fg=COLORS["muted"],
            font=("Segoe UI", 10, "bold"),
            anchor="w",
            padx=14,
            pady=10,
        )
        self.status_label.pack(fill="x", padx=20, pady=(0, 12))
        footer = tk.Frame(self, bg=COLORS["bg"])
        footer.pack(fill="x", padx=20, pady=(0, 18))
        actions = [
            ("Mark Done", self.handle_complete, COLORS["success"], COLORS["success_hover"]),
            ("Delete", self.handle_delete, COLORS["danger"], COLORS["danger_hover"]),
            ("Exit", self.destroy, COLORS["secondary"], COLORS["secondary_hover"]),
        ]
        for idx, (text, cmd, bg, hover) in enumerate(actions):
            footer.columnconfigure(idx, weight=1)
            pad_left = 0 if idx == 0 else 5
            pad_right = 0 if idx == len(actions) - 1 else 5
            self._make_button(footer, text, cmd, bg, hover).grid(
                row=0, column=idx, sticky="ew", padx=(pad_left, pad_right)
            )
        self.bind("<Return>", lambda _e: self.handle_add())
        self.bind("<Escape>", lambda _e: self.destroy())
        self.entry.focus_set()

    def _set_status(self, message: str, color: str) -> None:
        self.status_var.set(message)
        self.status_label.configure(fg=color)

    def _refresh_list(self) -> None:
        self.listbox.delete(0, tk.END)
        for idx, task in enumerate(self.tasks):
            mark = "✓" if task["done"] else " "
            self.listbox.insert(tk.END, f"[{mark}] #{task['id']}  {task['title']}")
            if task["done"]:
                self.listbox.itemconfig(idx, fg=COLORS["success"])
        total = len(self.tasks)
        done = sum(1 for task in self.tasks if task["done"])
        self.summary_var.set(f"{total} total • {done} done • {total - done} pending")

    def _selected_task_id(self) -> int | None:
        selection = self.listbox.curselection()
        if not selection:
            return None
        return self.tasks[selection[0]]["id"]

    def handle_add(self) -> None:
        raw = self.task_var.get()
        try:
            task = add_task(self.tasks, raw, self.data_file)
        except ValueError as err:
            self._set_status(f"Error: {err}", COLORS["error"])
            return
        self.task_var.set("")
        self._refresh_list()
        self._set_status(f"Added task #{task['id']}: '{task['title']}'.", COLORS["success"])

    def handle_complete(self) -> None:
        task_id = self._selected_task_id()
        if task_id is None:
            self._set_status("Error: Select a task to mark as done.", COLORS["error"])
            return
        try:
            task = complete_task(self.tasks, task_id, self.data_file)
        except KeyError as err:
            self._set_status(f"Error: {err}", COLORS["error"])
            return
        self._refresh_list()
        self._set_status(f"Completed task #{task['id']}: '{task['title']}'.", COLORS["success"])

    def handle_delete(self) -> None:
        task_id = self._selected_task_id()
        if task_id is None:
            self._set_status("Error: Select a task to delete.", COLORS["error"])
            return
        try:
            task = delete_task(self.tasks, task_id, self.data_file)
        except KeyError as err:
            self._set_status(f"Error: {err}", COLORS["error"])
            return
        self._refresh_list()
        self._set_status(f"Deleted task #{task['id']}: '{task['title']}'.", COLORS["muted"])

def print_tasks(tasks: list[dict[str, Any]]) -> None:
    if not tasks:
        print("\nNo tasks found.")
        return
    print("\nYour Tasks:")
    for task in tasks:
        mark = "✓" if task["done"] else " "
        print(f"  [{mark}] #{task['id']} - {task['title']}")

def prompt_task_id(prompt: str) -> int:
    raw = input(prompt).strip()
    return int(raw)

def cli_add(tasks: list[dict[str, Any]], data_file: Path) -> None:
    title = input("Enter task description: ")
    task = add_task(tasks, title, data_file)
    print(f"Added task #{task['id']}: '{task['title']}'.")

def cli_complete(tasks: list[dict[str, Any]], data_file: Path) -> None:
    task_id = prompt_task_id("Enter task ID to mark as done: ")
    task = complete_task(tasks, task_id, data_file)
    print(f"Marked task #{task['id']} as completed.")

def cli_delete(tasks: list[dict[str, Any]], data_file: Path) -> None:
    task_id = prompt_task_id("Enter task ID to delete: ")
    task = delete_task(tasks, task_id, data_file)
    print(f"Deleted task #{task['id']}: '{task['title']}'.")

def run_cli(data_file: Path = DATA_FILE) -> None:
    tasks = load_tasks(data_file)
    menu = {
        "1": ("Add Task", lambda: cli_add(tasks, data_file)),
        "2": ("List Tasks", lambda: print_tasks(tasks)),
        "3": ("Mark Task as Done", lambda: cli_complete(tasks, data_file)),
        "4": ("Delete Task", lambda: cli_delete(tasks, data_file)),
    }
    print("=== To-Do List Application ===")
    while True:
        print("\n1. Add Task | 2. List Tasks | 3. Mark Done | 4. Delete Task | 5. Exit")
        choice = input("Choose an option (1-5): ").strip()
        if choice == "5":
            print("Goodbye!")
            break
        if choice not in menu:
            print("Invalid choice. Please select 1-5.")
            continue
        try:
            menu[choice][1]()
        except ValueError as err:
            print(f"Invalid input: {err}")
        except KeyError as err:
            print(f"Not found: {err}")

def main() -> None:
    parser = argparse.ArgumentParser(description="Codveda To-Do List Application")
    parser.add_argument("--cli", action="store_true", help="Run in command-line mode")
    args = parser.parse_args()
    if args.cli:
        run_cli()
    else:
        app = TodoApp()
        app.mainloop()

if __name__ == "__main__":
    main()
