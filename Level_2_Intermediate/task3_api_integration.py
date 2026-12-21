import argparse
import threading
import tkinter as tk
from typing import Any
import requests

DEFAULT_CITY = "Manila"
GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"

WEATHER_CODES: dict[int, str] = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Foggy",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    71: "Slight snow",
    73: "Moderate snow",
    75: "Heavy snow",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    95: "Thunderstorm",
    96: "Thunderstorm with hail",
    99: "Severe thunderstorm",
}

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

METRIC_FIELDS: list[tuple[str, str]] = [
    ("feels_like", "Feels Like"),
    ("humidity", "Humidity"),
    ("wind", "Wind Speed"),
]

def fetch_json(url: str, params: dict[str, Any]) -> dict[str, Any]:
    response = requests.get(
        url,
        params=params,
        timeout=12,
        headers={"User-Agent": "Codveda-Python-Internship-API/1.0"},
    )
    response.raise_for_status()
    data = response.json()
    if not isinstance(data, dict):
        raise ValueError("Invalid API response format.")
    return data

def get_weather(city: str) -> dict[str, str]:
    clean_city = city.strip()
    if not clean_city:
        raise ValueError("Please enter a city name.")
    geo = fetch_json(GEOCODE_URL, {"name": clean_city, "count": 1, "language": "en"})
    results = geo.get("results") or []
    if not results:
        raise LookupError(f"City '{clean_city}' not found.")
    place = results[0]
    lat = place["latitude"]
    lon = place["longitude"]
    forecast = fetch_json(
        WEATHER_URL,
        {
            "latitude": lat,
            "longitude": lon,
            "current": "temperature_2m,apparent_temperature,relative_humidity_2m,wind_speed_10m,weather_code",
        },
    )
    current = forecast.get("current")
    if not isinstance(current, dict):
        raise ValueError("Missing weather data in API response.")
    code = int(current.get("weather_code", -1))
    country = place.get("country", "")
    location = f"{place['name']}, {country}" if country else place["name"]
    return {
        "location": location,
        "coords": f"{lat:.2f}°, {lon:.2f}°",
        "temp": f"{current['temperature_2m']} °C",
        "condition": WEATHER_CODES.get(code, f"Weather code {code}"),
        "feels_like": f"{current['apparent_temperature']} °C",
        "humidity": f"{current['relative_humidity_2m']}%",
        "wind": f"{current['wind_speed_10m']} km/h",
    }

class WeatherApiApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Codveda — Weather API Client")
        self.geometry("540x625")
        self.resizable(False, False)
        self.configure(bg=COLORS["bg"])
        self.city_var = tk.StringVar(value=DEFAULT_CITY)
        self.location_var = tk.StringVar(value="Enter a city to fetch live weather")
        self.temp_var = tk.StringVar(value="-- °C")
        self.condition_var = tk.StringVar(value="Waiting for request")
        self.status_var = tk.StringVar(value="Ready to query Open-Meteo API.")
        self.metric_vars = {key: tk.StringVar(value="--") for key, _ in METRIC_FIELDS}
        self._build_ui()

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
            text="Live Weather API Client",
            bg=COLORS["bg"],
            fg=COLORS["text"],
            font=("Segoe UI", 20, "bold"),
            anchor="w",
        ).pack(fill="x", padx=20)
        tk.Label(
            self,
            textvariable=self.location_var,
            bg=COLORS["bg"],
            fg=COLORS["muted"],
            font=("Segoe UI", 10, "bold"),
            anchor="w",
        ).pack(fill="x", padx=20, pady=(2, 12))
        search_row = tk.Frame(self, bg=COLORS["bg"])
        search_row.pack(fill="x", padx=20, pady=(0, 14))
        search_row.columnconfigure(0, weight=1)
        self.city_entry = tk.Entry(
            search_row,
            textvariable=self.city_var,
            bg=COLORS["input_bg"],
            fg=COLORS["text"],
            insertbackground=COLORS["text"],
            bd=0,
            highlightthickness=2,
            highlightbackground=COLORS["secondary"],
            highlightcolor=COLORS["primary"],
            font=("Segoe UI", 12),
        )
        self.city_entry.grid(row=0, column=0, sticky="nsew", ipady=7, padx=(0, 8))
        self.fetch_btn = self._make_button(
            search_row,
            "Fetch Weather",
            self.start_fetch,
            COLORS["primary"],
            COLORS["primary_hover"],
        )
        self.fetch_btn.grid(row=0, column=1, sticky="nsew")
        hero_card = tk.Frame(self, bg=COLORS["card_bg"], padx=18, pady=18)
        hero_card.pack(fill="x", padx=20, pady=(0, 12))
        tk.Label(
            hero_card,
            text="CURRENT TEMPERATURE",
            bg=COLORS["card_bg"],
            fg=COLORS["muted"],
            font=("Segoe UI", 9, "bold"),
            anchor="w",
        ).pack(fill="x")
        tk.Label(
            hero_card,
            textvariable=self.temp_var,
            bg=COLORS["card_bg"],
            fg=COLORS["primary"],
            font=("Segoe UI", 34, "bold"),
            anchor="w",
        ).pack(fill="x", pady=(4, 2))
        tk.Label(
            hero_card,
            textvariable=self.condition_var,
            bg=COLORS["card_bg"],
            fg=COLORS["text"],
            font=("Segoe UI", 13, "bold"),
            anchor="w",
        ).pack(fill="x")
        metrics_row = tk.Frame(self, bg=COLORS["bg"])
        metrics_row.pack(fill="x", padx=20, pady=(0, 12))
        for idx, (key, label) in enumerate(METRIC_FIELDS):
            metrics_row.columnconfigure(idx, weight=1)
            pad_left = 0 if idx == 0 else 5
            pad_right = 0 if idx == len(METRIC_FIELDS) - 1 else 5
            card = tk.Frame(metrics_row, bg=COLORS["card_bg"], padx=12, pady=14)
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
                textvariable=self.metric_vars[key],
                bg=COLORS["card_bg"],
                fg=COLORS["text"],
                font=("Segoe UI", 16, "bold"),
            ).pack(pady=(6, 0))
        self.status_label = tk.Label(
            self,
            textvariable=self.status_var,
            bg=COLORS["card_bg"],
            fg=COLORS["muted"],
            font=("Segoe UI", 10, "bold"),
            anchor="w",
            padx=14,
            pady=10,
            wraplength=470,
            justify="left",
        )
        self.status_label.pack(fill="x", padx=20, pady=(0, 14))
        footer = tk.Frame(self, bg=COLORS["bg"])
        footer.pack(fill="x", padx=20, pady=(0, 18))
        actions = [
            ("Sample: Tokyo", lambda: self.load_city("Tokyo")),
            ("Clear", self.clear_all),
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
        self.bind("<Return>", lambda _e: self.start_fetch())
        self.bind("<Escape>", lambda _e: self.destroy())

    def _set_status(self, message: str, color: str) -> None:
        self.status_var.set(message)
        self.status_label.configure(fg=color)

    def load_city(self, city: str) -> None:
        self.city_var.set(city)
        self.start_fetch()

    def clear_all(self) -> None:
        self.city_var.set("")
        self.location_var.set("Enter a city to fetch live weather")
        self.temp_var.set("-- °C")
        self.condition_var.set("Waiting for request")
        for var in self.metric_vars.values():
            var.set("--")
        self._set_status("Ready to query Open-Meteo API.", COLORS["muted"])

    def start_fetch(self) -> None:
        city = self.city_var.get()
        self.fetch_btn.configure(state="disabled")
        self._set_status(f"Fetching weather for '{city.strip()}' ...", COLORS["primary"])
        threading.Thread(target=self._fetch_worker, args=(city,), daemon=True).start()

    def _fetch_worker(self, city: str) -> None:
        try:
            data = get_weather(city)
            self.after(0, self._on_fetch_success, data)
        except (requests.RequestException, ValueError, LookupError, KeyError) as err:
            self.after(0, self._on_fetch_error, str(err))

    def _on_fetch_success(self, data: dict[str, str]) -> None:
        self.fetch_btn.configure(state="normal")
        self.location_var.set(f"{data['location']} ({data['coords']})")
        self.temp_var.set(data["temp"])
        self.condition_var.set(data["condition"])
        for key, var in self.metric_vars.items():
            var.set(data[key])
        self._set_status(
            f"Success: Live weather loaded for {data['location']}.",
            COLORS["success"],
        )

    def _on_fetch_error(self, error_msg: str) -> None:
        self.fetch_btn.configure(state="normal")
        self._set_status(f"Error: {error_msg}", COLORS["error"])

def run_cli(city: str = DEFAULT_CITY) -> None:
    query = city.strip() or input("Enter city name: ").strip()
    print(f"Fetching weather for '{query}' ...")
    try:
        data = get_weather(query)
    except (requests.RequestException, ValueError, LookupError, KeyError) as err:
        print(f"Error: {err}")
        return
    print(f"\nLocation   : {data['location']} ({data['coords']})")
    print(f"Temperature: {data['temp']}")
    print(f"Condition  : {data['condition']}")
    print(f"Feels Like : {data['feels_like']}")
    print(f"Humidity   : {data['humidity']}")
    print(f"Wind Speed : {data['wind']}")

def main() -> None:
    parser = argparse.ArgumentParser(description="Codveda Weather API Client")
    parser.add_argument("--cli", action="store_true", help="Run in command-line mode")
    parser.add_argument("--city", default=DEFAULT_CITY, help="City name to look up")
    args = parser.parse_args()
    if args.cli:
        run_cli(args.city)
    else:
        app = WeatherApiApp()
        app.mainloop()

if __name__ == "__main__":
    main()
