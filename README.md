# Music Library — Python + SQLite Analysis Project

A full music collection and playlist analysis system with zero external dependencies.

---

## Project Structure

```
music_library/
├── data/
│   └── music.db             ← SQLite database (auto-created)
├── reports/                 ← CSV exports land here
├── setup_db.py              ← Create & seed the database
├── queries.py               ← All SQL queries as reusable functions
├── analyze.py               ← Full formatted report in the terminal
├── manage.py                ← Interactive CLI (add tracks, playlists, etc.)
├── export_reports.py        ← Export all analyses to 18 CSV files
└── README.md
```

---

## Quick Start

> **Requirements**: Python 3.8+. No external packages needed.

```bash
python setup_db.py        # Step 1: create DB and seed sample data
python analyze.py         # Step 2: full analysis report in terminal
python manage.py          # Step 3: manage your library interactively
python export_reports.py  # Step 4: export CSVs for Excel / Sheets
```

---

## Seeded Sample Data

- **15 artists** — The Midnight, Daft Punk, Fleetwood Mac, Tame Impala, Kendrick Lamar, Billie Eilish, Arctic Monkeys, Nujabes, Boards of Canada, Massive Attack, Frank Ocean, Bon Iver, Tycho, and more
- **20 albums** with ratings
- **43 tracks** with full metadata (BPM, key, duration, play count, rating)
- **7 playlists** with curated track assignments
- **1,200 play history entries** spread over 12 months

---

## What Gets Analyzed

| Report | Description |
|---|---|
| Library Overview | Total artists, albums, tracks, duration, avg rating |
| By Genre | Tracks, plays, and avg rating per genre with bar chart |
| Top 15 Tracks | Most played tracks of all time |
| Top Artists | Ranked by total play count across all their tracks |
| Top Albums | Ranked by album rating |
| Highest Rated | Tracks sorted by user rating |
| Listening by Hour | When during the day music is played (ASCII chart) |
| Listening by Day | Most active days of the week |
| Monthly Trend | Plays per month over time |
| Source Breakdown | Library vs playlist vs radio vs search |
| Playlist Overview | Track count, duration, avg rating per playlist |
| Playlist Genre Mix | Genre distribution within each playlist |
| Most Playlisted | Tracks appearing in the most playlists |
| BPM Distribution | Tempo buckets (slow → very fast) with avg rating |
| Musical Keys | Most common keys in the collection |
| Track Duration | Length buckets and their avg play counts |
| Tracks by Decade | Library broken down by release decade |
| Recently Played | Last 20 history entries |

---

## Database Schema

### `artists`
Name, genre, country, year formed, active status.

### `albums`
Title, artist, release year, genre, label, track count, user rating.

### `tracks`
Full metadata per track: title, artist, album, duration, track number, genre, BPM, musical key, release year, all-time play count, user rating, date added.

### `playlists`
Named collections with description and public/private flag.

### `playlist_tracks`
Junction table linking tracks to playlists with position ordering.

### `play_history`
Every individual play event with timestamp and source (`library`, `playlist`, `radio`, `search`).

---

## Key SQL Concepts Used

- `JOIN` / `LEFT JOIN` — linking tracks to artists, albums, playlists, history
- `GROUP BY` + `SUM` / `COUNT` / `AVG` — all aggregation reports
- `CASE WHEN` — BPM buckets, duration buckets, day-of-week labels, decade grouping
- `strftime()` — extracting hour, day-of-week, month from timestamps
- `COALESCE` / `NULLIF` — handling null ratings and safe division
- `WITH` (subqueries) — top-N filtering in complex joins
- `UNIQUE` constraints — preventing duplicate playlist entries
- `CHECK` constraints — enforcing rating range and valid source values
- Subqueries in `SELECT` — library summary KPIs in a single query

---

## Extending the Project

- **Add your own tracks**: use `manage.py` or insert directly via SQL
- **New report**: add a function to `queries.py`, call it from `analyze.py` and `export_reports.py`
- **Audio features**: extend the `tracks` table with `energy`, `valence`, `loudness` columns
- **Multiple users**: add a `users` table and scope play history per user
- **PostgreSQL**: swap `sqlite3.connect()` for `psycopg2.connect()` — all SQL is standard
