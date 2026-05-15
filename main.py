import os
import sys
import time

import requests
import pandas as pd
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.status import Status

load_dotenv()

console = Console()

API_KEY = os.getenv("GOOGLE_PLACES_API_KEY")

if not API_KEY:
    console.print("[bold red]Error:[/] GOOGLE_PLACES_API_KEY not found. Please set it in the .env file.")
    sys.exit(1)


SEARCH_URL = "https://places.googleapis.com/v1/places:searchText"
OUTPUT_FILE = "output.csv"
STATES = ["Texas", "California"]


def fetch_venues(state_name):
    """Fetch live music venues in the given state using Places API (New) Text Search.

    Handles pagination via nextPageToken and deduplicates results by formattedAddress.
    """
    headers = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": API_KEY,
        "X-Goog-FieldMask": "places.displayName,places.formattedAddress,places.location,nextPageToken",
    }
    payload = {
        "textQuery": f"live music venues in {state_name}",
    }

    all_places = []
    seen = set()
    page = 1

    with Status(f"[cyan]Searching venues in {state_name}...", console=console) as status:
        while True:
            status.update(f"[cyan]Fetching page {page} for {state_name}...")
            response = requests.post(SEARCH_URL, headers=headers, json=payload)

            if response.status_code != 200:
                console.print(f"[bold red]Error:[/] API returned status {response.status_code}")
                console.print(f"[red]{response.text}[/]")
                break

            data = response.json()
            places = data.get("places", [])
            console.print(f"  [dim]Page {page}:[/] fetched [bold]{len(places)}[/] results")

            for place in places:
                address = place.get("formattedAddress", "")
                if address and address not in seen:
                    seen.add(address)
                    all_places.append(place)

            next_token = data.get("nextPageToken")
            if not next_token:
                break

            payload["pageToken"] = next_token
            page += 1
            time.sleep(2)

    console.print(f"  [green]Total unique venues for {state_name}: {len(all_places)}[/]\n")
    return all_places


def export_to_csv(venues):
    """Export venue list to a CSV file using Pandas."""
    rows = []
    for place in venues:
        raw_name = place.get("displayName", {})
        display_name = raw_name.get("text", "") if isinstance(raw_name, dict) else str(raw_name)
        display_name = display_name.strip()

        address = place.get("formattedAddress", "")
        address = address.replace("\n", " ").replace("\r", "").strip()
        address = " ".join(address.split())

        location = place.get("location", {})
        lat = float(location["latitude"]) if "latitude" in location else None
        lng = float(location["longitude"]) if "longitude" in location else None

        rows.append({
            "Venue Name": display_name,
            "Address": address,
            "Latitude": lat,
            "Longitude": lng,
        })

    df = pd.DataFrame(rows)
    df.to_csv(OUTPUT_FILE, index=False)
    console.print(f"[bold green]Success:[/] Exported {len(df)} venues to [underline]{OUTPUT_FILE}[/]\n")
    return df


def print_summary_table(df):
    """Print a rich table showing the first 5 venues."""
    table = Table(title="Sample Results (Top 5)", show_lines=True)
    table.add_column("#", style="dim", width=4)
    table.add_column("Venue Name", style="cyan", max_width=35)
    table.add_column("Address", style="white", max_width=45)
    table.add_column("Latitude", style="green", width=12)
    table.add_column("Longitude", style="green", width=12)

    for i, row in df.head(5).iterrows():
        table.add_row(
            str(i + 1),
            str(row["Venue Name"]),
            str(row["Address"]),
            str(row["Latitude"]),
            str(row["Longitude"]),
        )

    console.print(table)


def main():
    console.print(
        Panel.fit(
            "[bold magenta]Live Music Finder[/]\n[dim]Google Places API (New) — Text Search Scraper[/]",
            border_style="bright_magenta",
            padding=(1, 4),
        )
    )
    console.print()
    console.print(f"[blue]Info:[/] API key loaded: {'*' * 4}{API_KEY[-4:]}")
    console.print(f"[blue]Info:[/] Target states: {', '.join(STATES)}\n")

    all_venues = []
    for state in STATES:
        console.print(f"[blue]Info:[/] Starting search for [bold]{state}[/]...")
        venues = fetch_venues(state)
        all_venues.extend(venues)

    df = export_to_csv(all_venues)
    print_summary_table(df)


if __name__ == "__main__":
    main()
