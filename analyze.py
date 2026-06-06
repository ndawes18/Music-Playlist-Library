"""
analyze.py — Full music library analysis report printed to the terminal.
Usage: python analyze.py
"""

from queries import (
    get_conn, library_summary, library_by_genre,
    top_tracks, top_artists, top_albums, highest_rated_tracks,
    listening_by_hour, listening_by_day_of_week, monthly_listening_trend,
    listening_by_source, recently_played,
    playlist_overview, playlist_genre_breakdown, tracks_in_most_playlists,
    bpm_distribution, most_common_keys, duration_analysis, tracks_by_decade,
)
from datetime import datetime


# ── Helpers ───────────────────────────────────────────────────────────────────

def hr(char="─", w=76): print(char * w)

def section(title):
    print(); hr("═"); print(f"  {title}"); hr("═")

def fmt_duration(sec):
    sec = int(sec or 0)
    h, m, s = sec // 3600, (sec % 3600) // 60, sec % 60
    return f"{h}h {m:02d}m" if h else f"{m}m {s:02d}s"

def table(rows, headers, fmts=None):
    if not rows:
        print("  (no data)"); return
    cols = len(headers)
    fmts = fmts or ["{}"] * cols
    str_rows = []
    for r in rows:
        vals = list(r)
        cells = []
        for i in range(cols):
            v = vals[i] if vals[i] is not None else 0
            try:    cells.append(fmts[i].format(v))
            except: cells.append(str(v) if v is not None else "—")
        str_rows.append(cells)
    widths = [max(len(h), max(len(sr[i]) for sr in str_rows)) for i, h in enumerate(headers)]
    fmt_str = "  " + "  ".join(f"{{:<{w}}}" for w in widths)
    print(fmt_str.format(*headers)); hr()
    for sr in str_rows:
        print(fmt_str.format(*sr))


# ── Report sections ───────────────────────────────────────────────────────────

def report_summary(conn):
    section("🎵  MUSIC LIBRARY OVERVIEW")
    s = library_summary(conn)
    total_sec = s["total_duration_sec"] or 0
    print(f"  {'Artists':<28} {s['total_artists']}")
    print(f"  {'Albums':<28} {s['total_albums']}")
    print(f"  {'Tracks':<28} {s['total_tracks']}")
    print(f"  {'Playlists':<28} {s['total_playlists']}")
    print(f"  {'Total library duration':<28} {fmt_duration(total_sec)}")
    print(f"  {'Average track rating':<28} {s['avg_track_rating']} / 10")
    print(f"  {'Total all-time plays':<28} {s['total_plays']:,}")
    print(f"  {'Play history entries':<28} {s['history_entries']:,}")


def report_by_genre(conn):
    section("🎸  LIBRARY BY GENRE")
    rows = library_by_genre(conn)
    print(f"  {'Genre':<22}  {'Tracks':>6}  {'Plays':>8}  {'Avg Rating':>10}  {'Avg Dur':>8}  Bar")
    hr()
    max_plays = max(r["total_plays"] for r in rows) or 1
    for r in rows:
        bar = "█" * int(r["total_plays"] / max_plays * 24)
        print(f"  {r['genre']:<22}  {r['tracks']:>6}  {r['total_plays']:>8,}  "
              f"{r['avg_rating']:>10}  {r['avg_duration_min']:>7}m  {bar}")


def report_top_tracks(conn):
    section("🏆  TOP 15 MOST PLAYED TRACKS")
    rows = top_tracks(conn, 15)
    print(f"  {'#':<3} {'Title':<26} {'Artist':<20} {'Genre':<18} {'Plays':>6}  {'Dur':>6}  {'★':>4}")
    hr()
    for i, r in enumerate(rows, 1):
        dur = fmt_duration(r["duration_min"] * 60)
        print(f"  {i:<3} {r['title']:<26} {r['artist']:<20} {r['genre']:<18} "
              f"{r['play_count']:>6,}  {dur:>6}  {r['rating'] or '—':>4}")


def report_top_artists(conn):
    section("🎤  TOP ARTISTS BY TOTAL PLAYS")
    rows = top_artists(conn, 10)
    table(rows,
          ["Artist", "Genre", "Country", "Tracks", "Total Plays", "Avg Rating", "Top Track Plays"],
          ["{}", "{}", "{}", "{}", "{:,}", "{}", "{:,}"])


def report_top_albums(conn):
    section("💿  TOP ALBUMS BY RATING")
    rows = top_albums(conn, 10)
    table(rows,
          ["Album", "Artist", "Year", "Genre", "Tracks", "Plays", "Avg ★", "Album ★", "Min"],
          ["{}", "{}", "{}", "{}", "{}", "{:,}", "{}", "{}", "{}"])


def report_highest_rated(conn):
    section("⭐  HIGHEST RATED TRACKS")
    rows = highest_rated_tracks(conn, 15)
    print(f"  {'Title':<28} {'Artist':<20} {'Genre':<18} {'★':>4}  {'Plays':>6}  {'Year':>4}")
    hr()
    for r in rows:
        print(f"  {r['title']:<28} {r['artist']:<20} {r['genre']:<18} "
              f"{r['rating']:>4}  {r['play_count']:>6,}  {r['release_year']:>4}")


def report_listening_hours(conn):
    section("🕐  LISTENING ACTIVITY BY HOUR OF DAY")
    rows = listening_by_hour(conn)
    if not rows: print("  (no data)"); return
    max_p = max(r["plays"] for r in rows) or 1
    bar_w = 36
    for r in rows:
        bar  = "█" * int(r["plays"] / max_p * bar_w)
        ampm = f"{'AM' if r['hour'] < 12 else 'PM'}"
        h12  = r["hour"] % 12 or 12
        label = f"{h12:>2}{ampm}"
        print(f"  {label}  {r['plays']:>4}  {bar}")


def report_listening_days(conn):
    section("📅  LISTENING ACTIVITY BY DAY OF WEEK")
    rows = listening_by_day_of_week(conn)
    max_p = max(r["plays"] for r in rows) or 1
    for r in rows:
        bar = "█" * int(r["plays"] / max_p * 36)
        print(f"  {r['day_name']:<12}  {r['plays']:>4}  {bar}")


def report_monthly_trend(conn):
    section("📈  MONTHLY LISTENING TREND")
    rows = monthly_listening_trend(conn)
    max_p = max(r["plays"] for r in rows) or 1
    print(f"  {'Month':<10}  {'Plays':>5}  {'Unique':>6}  Chart")
    hr()
    for r in rows:
        bar = "█" * int(r["plays"] / max_p * 30)
        print(f"  {r['month']:<10}  {r['plays']:>5}  {r['unique_tracks']:>6}  {bar}")


def report_source(conn):
    section("📡  HOW TRACKS ARE PLAYED  (source breakdown)")
    rows = listening_by_source(conn)
    table(rows, ["Source", "Plays", "Unique Tracks", "% of Total"],
          ["{}", "{:,}", "{:,}", "{}%"])


def report_playlists(conn):
    section("📋  PLAYLIST OVERVIEW")
    rows = playlist_overview(conn)
    print(f"  {'Playlist':<26}  {'Public':>6}  {'Tracks':>6}  {'Minutes':>7}  {'Avg ★':>6}  {'Plays':>7}  {'Created'}")
    hr()
    for r in rows:
        pub = "Yes" if r["is_public"] else "No"
        print(f"  {r['name']:<26}  {pub:>6}  {r['track_count']:>6}  "
              f"{r['total_min']:>7}  {r['avg_rating'] or '—':>6}  {r['total_plays'] or 0:>7,}  {r['created_date']}")


def report_playlist_genres(conn):
    section("🎨  GENRE MIX PER PLAYLIST")
    rows = playlist_genre_breakdown(conn)
    current_pl = None
    for r in rows:
        if r["playlist"] != current_pl:
            if current_pl:
                print()
            print(f"  ▶  {r['playlist']}")
            current_pl = r["playlist"]
        bar = "█" * r["tracks"]
        print(f"     {r['genre']:<22}  {r['tracks']:>2} track(s)  {bar}")


def report_ubiquitous_tracks(conn):
    section("🔗  TRACKS IN THE MOST PLAYLISTS")
    rows = tracks_in_most_playlists(conn, 10)
    table(rows, ["Title", "Artist", "Genre", "Rating", "Playlists", "All-time Plays"],
          ["{}", "{}", "{}", "{}", "{}", "{:,}"])


def report_bpm(conn):
    section("🥁  BPM (TEMPO) DISTRIBUTION")
    rows = bpm_distribution(conn)
    max_t = max(r["track_count"] for r in rows) or 1
    print(f"  {'BPM Range':<24}  {'Tracks':>6}  {'Avg BPM':>7}  {'Avg ★':>6}  {'Plays':>7}  Bar")
    hr()
    for r in rows:
        bar = "█" * int(r["track_count"] / max_t * 20)
        print(f"  {r['bpm_range']:<24}  {r['track_count']:>6}  {r['avg_bpm']:>7}  "
              f"{r['avg_rating']:>6}  {r['total_plays']:>7,}  {bar}")


def report_keys(conn):
    section("🎹  MOST COMMON MUSICAL KEYS")
    rows = most_common_keys(conn)
    table(rows, ["Key", "Tracks", "Total Plays", "Avg Rating"],
          ["{}", "{}", "{:,}", "{}"])


def report_duration(conn):
    section("⏱️   TRACK LENGTH DISTRIBUTION")
    rows = duration_analysis(conn)
    table(rows, ["Duration", "Tracks", "Avg Plays", "Avg Rating"],
          ["{}", "{}", "{}", "{}"])


def report_decades(conn):
    section("🕰️   TRACKS BY RELEASE DECADE")
    rows = tracks_by_decade(conn)
    max_p = max(r["total_plays"] for r in rows) or 1
    print(f"  {'Decade':<8}  {'Tracks':>6}  {'Plays':>8}  {'Avg ★':>6}  {'Avg Dur':>8}  Bar")
    hr()
    for r in rows:
        bar = "█" * int(r["total_plays"] / max_p * 24)
        print(f"  {r['decade']}s    {r['tracks']:>6}  {r['total_plays']:>8,}  "
              f"{r['avg_rating']:>6}  {r['avg_duration_min']:>7}m  {bar}")


def report_recently_played(conn):
    section("🕙  RECENTLY PLAYED  (last 20 history entries)")
    rows = recently_played(conn, 20)
    print(f"  {'Played At':<20}  {'Title':<28}  {'Artist':<20}  {'Genre':<18}  {'Source'}")
    hr()
    for r in rows:
        print(f"  {r['played_at']:<20}  {r['title']:<28}  {r['artist']:<20}  "
              f"{r['genre']:<18}  {r['source']}")


# ── Entry point ───────────────────────────────────────────────────────────────

def run_all():
    print("\n" + "═"*76)
    print("   MUSIC LIBRARY — FULL ANALYSIS REPORT")
    print(f"   Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print("═"*76)

    with get_conn() as conn:
        report_summary(conn)
        report_by_genre(conn)
        report_top_tracks(conn)
        report_top_artists(conn)
        report_top_albums(conn)
        report_highest_rated(conn)
        report_listening_hours(conn)
        report_listening_days(conn)
        report_monthly_trend(conn)
        report_source(conn)
        report_playlists(conn)
        report_playlist_genres(conn)
        report_ubiquitous_tracks(conn)
        report_bpm(conn)
        report_keys(conn)
        report_duration(conn)
        report_decades(conn)
        report_recently_played(conn)

    print("\n" + "═"*76)
    print("   END OF REPORT")
    print("═"*76 + "\n")


if __name__ == "__main__":
    run_all()
