import argparse
import csv
from pathlib import Path
import threading
import tkinter as tk
from tkinter import ttk
from bs4 import BeautifulSoup
import requests

DEFAULT_URL = "https://books.toscrape.com/"
OUTPUT_CSV = Path(__file__).with_name("scraped_books.csv")
CSV_FIELDS = ["title", "price", "rating", "availability"]

RATING_WORDS: dict[str, str] = {
    "One": "1/5",
    "Two": "2/5",
    "Three": "3/5",
    "Four": "4/5",
    "Five": "5/5",
}

COLORS: dict[str, str] = {
    "bg": "#1E1E2E",
    "card_bg": "#181825",
    "input_bg": "#2A2B3D",
    "row_alt": "#222336",
    "text": "#F8FAFC",
    "muted": "#94A3B8",
    "primary": "#3B82F6",
    "primary_hover": "#2563EB",
    "secondary": "#36384E",
    "secondary_hover": "#454863",
    "success": "#10B981",
    "error": "#F87171",
}

COLUMNS: list[tuple[str, str, int, str]] = [
    ("num", "#", 45, "center"),
    ("title", "Title", 330, "w"),
    ("price", "Price", 85, "center"),
    ("rating", "Rating", 75, "center"),
    ("availability", "Availability", 110, "center"),
]

def fetch_html(url: str) -> str:
    clean_url = url.strip()
    if not clean_url.startswith(("http://", "https://")):
        raise ValueError("URL must start with http:// or https://")
    response = requests.get(
        clean_url,
        timeout=15,
        headers={"User-Agent": "Codveda-Python-Internship-Scraper/1.0"},
    )
    response.raise_for_status()
    response.encoding = "utf-8"
    return response.text

def parse_rating(card) -> str:
    rating_tag = card.select_one("p.star-rating")
    if not rating_tag:
        return "N/A"
    for cls in rating_tag.get("class", []):
        if cls in RATING_WORDS:
            return RATING_WORDS[cls]
    return "N/A"

def parse_books(html: str) -> list[dict[str, str]]:
    soup = BeautifulSoup(html, "html.parser")
    books: list[dict[str, str]] = []
    for card in soup.select("article.product_pod"):
        title_tag = card.select_one("h3 a")
        price_tag = card.select_one("p.price_color")
        avail_tag = card.select_one("p.instock.availability")
        title = title_tag.get("title", "").strip() if title_tag else ""
        if not title and title_tag:
            title = title_tag.get_text(strip=True)
        price = price_tag.get_text(strip=True) if price_tag else "N/A"
        availability = " ".join(avail_tag.get_text().split()) if avail_tag else "N/A"
        books.append({
            "title": title,
            "price": price,
            "rating": parse_rating(card),
            "availability": availability,
        })
    return books

def save_books_csv(books: list[dict[str, str]], output_file: Path = OUTPUT_CSV) -> None:
    with output_file.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_FIELDS)
        writer.writeheader()
        writer.writerows(books)

def scrape_books(url: str, output_file: Path = OUTPUT_CSV) -> list[dict[str, str]]:
    html = fetch_html(url)
    books = parse_books(html)
    if not books:
        raise ValueError("No book records found on the target page.")
    save_books_csv(books, output_file)
    return books

class ScraperApp(tk.Tk):
    def __init__(self, output_file: Path = OUTPUT_CSV) -> None:
        super().__init__()
        self.output_file = output_file
        self.title("Codveda — Web Data Scraper")
        self.geometry("700x650")
        self.resizable(False, False)
        self.configure(bg=COLORS["bg"])
        self.url_var = tk.StringVar(value=DEFAULT_URL)
        self.status_var = tk.StringVar(value=f"Ready to scrape {DEFAULT_URL}")
        self.summary_var = tk.StringVar(value="0 books scraped")
        self._configure_styles()
        self._build_ui()

    def _configure_styles(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(
            "Codveda.Treeview",
            background=COLORS["card_bg"],
            foreground=COLORS["text"],
            fieldbackground=COLORS["card_bg"],
            borderwidth=0,
            rowheight=28,
            font=("Segoe UI", 10),
        )
        style.configure(
            "Codveda.Treeview.Heading",
            background=COLORS["input_bg"],
            foreground=COLORS["text"],
            borderwidth=0,
            font=("Segoe UI", 10, "bold"),
        )
        style.map(
            "Codveda.Treeview",
            background=[("selected", COLORS["primary"])],
            foreground=[("selected", COLORS["text"])],
        )

    def _make_button(
        self,
        parent: tk.Widget,
        text: str,
        command,
        bg: str,
        hover: str,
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
            text="Web Data Scraper",
            bg=COLORS["bg"],
            fg=COLORS["text"],
            font=("Segoe UI", 20, "bold"),
            anchor="w",
        ).pack(fill="x", padx=20)
        tk.Label(
            self,
            textvariable=self.summary_var,
            bg=COLORS["bg"],
            fg=COLORS["muted"],
            font=("Segoe UI", 10, "bold"),
            anchor="w",
        ).pack(fill="x", padx=20, pady=(2, 12))
        url_row = tk.Frame(self, bg=COLORS["bg"])
        url_row.pack(fill="x", padx=20, pady=(0, 12))
        url_row.columnconfigure(0, weight=1)
        self.url_entry = tk.Entry(
            url_row,
            textvariable=self.url_var,
            bg=COLORS["input_bg"],
            fg=COLORS["text"],
            insertbackground=COLORS["text"],
            bd=0,
            highlightthickness=2,
            highlightbackground=COLORS["secondary"],
            highlightcolor=COLORS["primary"],
            font=("Segoe UI", 11),
        )
        self.url_entry.grid(row=0, column=0, sticky="nsew", ipady=7, padx=(0, 8))
        self.scrape_btn = self._make_button(
            url_row,
            "Scrape & Save CSV",
            self.start_scrape,
            COLORS["primary"],
            COLORS["primary_hover"],
        )
        self.scrape_btn.grid(row=0, column=1, sticky="nsew")
        table_card = tk.Frame(self, bg=COLORS["card_bg"], padx=8, pady=8)
        table_card.pack(fill="both", expand=True, padx=20, pady=(0, 12))
        self.tree = ttk.Treeview(
            table_card,
            columns=[col[0] for col in COLUMNS],
            show="headings",
            style="Codveda.Treeview",
            height=9,
        )
        for col_id, heading, width, anchor in COLUMNS:
            self.tree.heading(col_id, text=heading)
            self.tree.column(col_id, width=width, anchor=anchor, stretch=(col_id == "title"))
        scrollbar = ttk.Scrollbar(table_card, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.status_label = tk.Label(
            self,
            textvariable=self.status_var,
            bg=COLORS["card_bg"],
            fg=COLORS["muted"],
            font=("Segoe UI", 10, "bold"),
            anchor="w",
            padx=14,
            pady=10,
            wraplength=630,
            justify="left",
        )
        self.status_label.pack(fill="x", padx=20, pady=(0, 12))
        footer = tk.Frame(self, bg=COLORS["bg"])
        footer.pack(fill="x", padx=20, pady=(0, 18))
        actions = [
            ("Reset URL", self.reset_url),
            ("Clear Table", self.clear_table),
            ("Exit", self.destroy),
        ]
        for idx, (text, cmd) in enumerate(actions):
            footer.columnconfigure(idx, weight=1)
            pad_left = 0 if idx == 0 else 5
            pad_right = 0 if idx == len(actions) - 1 else 5
            self._make_button(
                footer,
                text,
                cmd,
                COLORS["secondary"],
                COLORS["secondary_hover"],
            ).grid(row=0, column=idx, sticky="ew", padx=(pad_left, pad_right))
        self.bind("<Return>", lambda _e: self.start_scrape())
        self.bind("<Escape>", lambda _e: self.destroy())

    def _set_status(self, message: str, color: str) -> None:
        self.status_var.set(message)
        self.status_label.configure(fg=color)

    def populate_table(self, books: list[dict[str, str]]) -> None:
        self.tree.delete(*self.tree.get_children())
        for idx, book in enumerate(books, start=1):
            self.tree.insert(
                "",
                "end",
                values=(idx, book["title"], book["price"], book["rating"], book["availability"]),
            )
        self.summary_var.set(f"{len(books)} books scraped • saved to {self.output_file.name}")

    def reset_url(self) -> None:
        self.url_var.set(DEFAULT_URL)
        self._set_status(f"Ready to scrape {DEFAULT_URL}", COLORS["muted"])

    def clear_table(self) -> None:
        self.tree.delete(*self.tree.get_children())
        self.summary_var.set("0 books scraped")
        self._set_status(f"Ready to scrape {self.url_var.get().strip() or DEFAULT_URL}", COLORS["muted"])

    def start_scrape(self) -> None:
        url = self.url_var.get().strip()
        self.scrape_btn.configure(state="disabled")
        self._set_status(f"Scraping {url} ...", COLORS["primary"])
        threading.Thread(target=self._scrape_worker, args=(url,), daemon=True).start()

    def _scrape_worker(self, url: str) -> None:
        try:
            books = scrape_books(url, self.output_file)
            self.after(0, self._on_scrape_success, books)
        except (requests.RequestException, ValueError, OSError) as err:
            self.after(0, self._on_scrape_error, str(err))

    def _on_scrape_success(self, books: list[dict[str, str]]) -> None:
        self.scrape_btn.configure(state="normal")
        self.populate_table(books)
        self._set_status(
            f"Success: Scraped {len(books)} books and saved to '{self.output_file.name}'.",
            COLORS["success"],
        )

    def _on_scrape_error(self, error_msg: str) -> None:
        self.scrape_btn.configure(state="normal")
        self._set_status(f"Error: {error_msg}", COLORS["error"])

def run_cli(url: str = DEFAULT_URL, output_file: Path = OUTPUT_CSV) -> None:
    print(f"Scraping {url} ...")
    try:
        books = scrape_books(url, output_file)
    except (requests.RequestException, ValueError, OSError) as err:
        print(f"Error: {err}")
        return
    print(f"Saved {len(books)} books to {output_file}:\n")
    for idx, book in enumerate(books, start=1):
        print(f"{idx:>2}. {book['title']} | {book['price']} | {book['rating']} | {book['availability']}")

def main() -> None:
    parser = argparse.ArgumentParser(description="Codveda Web Data Scraper")
    parser.add_argument("--cli", action="store_true", help="Run in command-line mode")
    parser.add_argument("--url", default=DEFAULT_URL, help="Target URL to scrape")
    args = parser.parse_args()
    if args.cli:
        run_cli(args.url)
    else:
        app = ScraperApp()
        app.mainloop()

if __name__ == "__main__":
    main()
