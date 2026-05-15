# Live Music Venues Scraper

A Python script that discovers live music venues across US states using the **Google Places API (New)** and exports structured data to CSV.

## What It Does

1. Queries the Google Places Text Search endpoint for live music venues in each configured state.
2. Automatically paginates through all available results to maximize coverage.
3. Deduplicates entries by address to ensure clean, reliable data.
4. Exports the final dataset to `output.csv` with the following columns:
   - **Venue Name**
   - **Address**
   - **Latitude**
   - **Longitude**

Currently configured to search **Texas** and **California** as a demonstration.

## Technical Highlights

| Feature | Detail |
|---------|--------|
| **API Version** | Google Places API (New) — uses the `places:searchText` REST endpoint with header-based authentication and field masks for cost efficiency. |
| **Pagination** | Follows `nextPageToken` across multiple requests to retrieve the full result set, not just the first 20 results. |
| **Deduplication** | Tracks seen addresses in a set to prevent duplicate venue entries across pages or overlapping queries. |
| **Output** | Pandas DataFrame exported to CSV for easy import into Excel, Google Sheets, or downstream pipelines. |

## Setup

### Prerequisites

- Python 3.9+
- A valid Google Cloud project with the **Places API (New)** enabled
- An API key with access to the Places API

### Installation

```bash
pip install -r requirements.txt
```

### Environment Configuration

Create or edit the `.env` file in the project root:

```
GOOGLE_PLACES_API_KEY=your_actual_api_key_here
```

> **Note:** Never commit your real API key to version control. The `.env` file should remain local.

## Usage

```bash
python main.py
```

The script will:
1. Load your API key from `.env`
2. Query venues for each state sequentially
3. Print progress (pages fetched, unique venue counts)
4. Write results to `output.csv` in the project directory

## Project Structure

```
live_music_venues_demo/
├── main.py              # Core scraper logic
├── requirements.txt     # Python dependencies
├── .env                 # API key (not committed)
├── output.csv           # Generated output (after running)
└── README.md
```

## Dependencies

- **requests** — HTTP client for API calls
- **pandas** — Data manipulation and CSV export
- **python-dotenv** — Secure environment variable loading
