"""
export_reports.py — Exports all analyses to CSV files in /reports.
Usage: python export_reports.py
"""

import csv
from pathlib import Path
from queries import (
    get_conn, library_summary, library_by_genre,
    top_tracks, top_artists, top_albums, highest_rated_tracks,
    listening_by_hour, listening_by_day_of_week, monthly_listening_trend,
    listening_by_source, recently_played,
    playlist_overview, playlist_genre_breakdown, tracks_in_most_playlists,
    bpm_distribution, most_common_keys, duration_analysis, tracks_by_decade,
)

REPORTS_DIR = Path("reports")
REPORTS_DIR.mkdir(exist_ok=True)


def write_csv(filename, rows):
    path = REPORTS_DIR / filename
    if not rows:
        print(f"  ⚠️  {filename} — no data"); return
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(rows[0].keys())
        for r in rows:
            w.writerow(list(r))
    print(f"  ✅  {filename}  ({len(rows)} rows)")


def write_kv_csv(filename, row):
    path = REPORTS_DIR / filename
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Metric", "Value"])
        for k in row.keys():
            w.writerow([k, row[k]])
    print(f"  ✅  {filename}")


def run():
    print("\n🎵  Exporting music library reports to /reports …\n")
    with get_conn() as conn:
        write_kv_csv("00_library_summary.csv",           library_summary(conn))
        write_csv("01_library_by_genre.csv",             library_by_genre(conn))
        write_csv("02_top_tracks.csv",                   top_tracks(conn, 20))
        write_csv("03_top_artists.csv",                  top_artists(conn, 15))
        write_csv("04_top_albums.csv",                   top_albums(conn, 15))
        write_csv("05_highest_rated_tracks.csv",         highest_rated_tracks(conn, 20))
        write_csv("06_listening_by_hour.csv",            listening_by_hour(conn))
        write_csv("07_listening_by_day.csv",             listening_by_day_of_week(conn))
        write_csv("08_monthly_listening_trend.csv",      monthly_listening_trend(conn))
        write_csv("09_listening_by_source.csv",          listening_by_source(conn))
        write_csv("10_playlist_overview.csv",            playlist_overview(conn))
        write_csv("11_playlist_genre_breakdown.csv",     playlist_genre_breakdown(conn))
        write_csv("12_tracks_in_most_playlists.csv",     tracks_in_most_playlists(conn, 15))
        write_csv("13_bpm_distribution.csv",             bpm_distribution(conn))
        write_csv("14_most_common_keys.csv",             most_common_keys(conn))
        write_csv("15_duration_analysis.csv",            duration_analysis(conn))
        write_csv("16_tracks_by_decade.csv",             tracks_by_decade(conn))
        write_csv("17_recently_played.csv",              recently_played(conn, 50))
    print(f"\n  Reports saved to: {REPORTS_DIR.resolve()}")


if __name__ == "__main__":
    run()
