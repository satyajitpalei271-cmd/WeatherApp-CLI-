# main.py – Simple Weather CLI using wttr.in
"""Weather CLI

A tiny command‑line utility that fetches current weather for a given location
using the free ``wttr.in`` service (no API key required).

Usage:
    python -m weather_cli <city>
    python -m weather_cli "New York"

If no city is supplied, ``wttr.in`` will attempt to determine your location
based on your IP address.
"""

import argparse
import sys
from typing import Any, Dict

import requests

# Optional: colored output if `colorama` is installed
try:
    from colorama import Fore, Style, init as colorama_init
    colorama_init(autoreset=True)
    COLOR_ENABLED = True
except Exception:
    COLOR_ENABLED = False
    class _Dummy:
        def __getattr__(self, name):
            return ""
    Fore = Style = _Dummy()

API_URL = "https://wttr.in/{}?format=j1"


def fetch_weather(location: str) -> Dict[str, Any]:
    """Fetch weather JSON from wttr.in for *location*.

    Parameters
    ----------
    location: str
        City name, airport code, or empty string for automatic detection.

    Returns
    -------
    dict
        Parsed JSON response.
    """
    try:
        url = API_URL.format(location if location else "")
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as exc:
        print(f"{Fore.RED if COLOR_ENABLED else ''}Error fetching weather data: {exc}{Style.RESET_ALL if COLOR_ENABLED else ''}")
        sys.exit(1)


def format_weather(data: Dict[str, Any]) -> str:
    """Create a human‑readable weather string from wttr.in JSON.
    """
    # The JSON structure from wttr.in is documented at https://github.com/chubin/wttr.in
    # We are interested in the first element of "current_condition".
    cur = data.get("current_condition", [{}])[0]
    weather_desc = cur.get("weatherDesc", [{}])[0].get("value", "N/A")
    temp_c = cur.get("temp_C", "N/A")
    feels_c = cur.get("FeelsLikeC", "N/A")
    humidity = cur.get("humidity", "N/A")
    wind_kph = cur.get("windspeedKmph", "N/A")
    wind_dir = cur.get("winddir16Point", "N/A")

    lines = []
    lines.append(f"{Fore.CYAN if COLOR_ENABLED else ''}Weather:{Style.RESET_ALL if COLOR_ENABLED else ''} {weather_desc}")
    lines.append(f"{Fore.YELLOW if COLOR_ENABLED else ''}Temperature:{Style.RESET_ALL if COLOR_ENABLED else ''} {temp_c}°C (feels like {feels_c}°C)")
    lines.append(f"{Fore.MAGENTA if COLOR_ENABLED else ''}Humidity:{Style.RESET_ALL if COLOR_ENABLED else ''} {humidity}%")
    lines.append(f"{Fore.GREEN if COLOR_ENABLED else ''}Wind:{Style.RESET_ALL if COLOR_ENABLED else ''} {wind_kph} km/h {wind_dir}")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Simple weather CLI using wttr.in")
    parser.add_argument("location", nargs="?", default="", help="City name or location (default: auto‑detect)")
    args = parser.parse_args()

    data = fetch_weather(args.location)
    output = format_weather(data)
    print(output)


if __name__ == "__main__":
    main()
