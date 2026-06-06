"""
queries.py — All SQL analysis functions for the music library.
"""

import sqlite3
from pathlib import Path

DB_PATH = Path("data/music.db")


def get_conn():
    if not DB_PATH.exists():
        raise FileNotFoundError(f"Database not found at {DB_PATH}. Run setup_db.py first.")
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# ─────────────────────────────────────────────
#  LIBRARY OVERVIEW
# ─────────────────────────────────────────────

def library_summary(conn):
    """Top-level stats for the whole library."""
    return conn.execute("""
        SELECT
            (SELECT COUNT(*) FROM artists)                       AS total_artists,
            (SELECT COUNT(*) FROM albums)                        AS total_albums,
            (SELECT COUNT(*) FROM tracks)                        AS total_tracks,
            (SELECT COUNT(*) FROM playlists)                     AS total_playlists,
            (SELECT SUM(duration_sec) FROM tracks)               AS total_duration_sec,
            (SELECT ROUND(AVG(rating),2) FROM tracks
             WHERE rating IS NOT NULL)                           AS avg_track_rating,
            (SELECT SUM(play_count) FROM tracks)                 AS total_plays,
            (SELECT COUNT(*) FROM play_history)                  AS history_entries
    """).fetchone()


def library_by_genre(conn):
    """Track count, total plays, and avg rating grouped by genre."""
    return conn.execute("""
        SELECT
            genre,
            COUNT(*)                        AS tracks,
            SUM(play_count)                 AS total_plays,
            ROUND(AVG(rating), 2)           AS avg_rating,
            ROUND(AVG(duration_sec)/60.0,2) AS avg_duration_min,
            SUM(duration_sec)               AS total_sec
        FROM tracks
        WHERE genre IS NOT NULL
        GROUP BY genre
        ORDER BY total_plays DESC
    """).fetchall()


# ─────────────────────────────────────────────
#  TOP CHARTS
# ─────────────────────────────────────────────

def top_tracks(conn, limit=15):
    """Most played tracks of all time."""
    return conn.execute("""
        SELECT
            t.title,
            a.name                              AS artist,
            al.title                            AS album,
            t.genre,
            t.play_count,
            ROUND(t.duration_sec / 60.0, 2)    AS duration_min,
            t.rating,
            t.release_year
        FROM tracks t
        JOIN artists a  ON a.id  = t.artist_id
        LEFT JOIN albums al ON al.id = t.album_id
        ORDER BY t.play_count DESC
        LIMIT ?
    """, (limit,)).fetchall()


def top_artists(conn, limit=10):
    """Artists ranked by total play count across all their tracks."""
    return conn.execute("""
        SELECT
            a.name,
            a.genre,
            a.country,
            COUNT(t.id)             AS track_count,
            SUM(t.play_count)       AS total_plays,
            ROUND(AVG(t.rating),2)  AS avg_rating,
            MAX(t.play_count)       AS top_track_plays
        FROM artists a
        JOIN tracks t ON t.artist_id = a.id
        GROUP BY a.id
        ORDER BY total_plays DESC
        LIMIT ?
    """, (limit,)).fetchall()


def top_albums(conn, limit=10):
    """Albums ranked by average track rating."""
    return conn.execute("""
        SELECT
            al.title                            AS album,
            a.name                              AS artist,
            al.release_year,
            al.genre,
            COUNT(t.id)                         AS tracks_in_library,
            SUM(t.play_count)                   AS total_plays,
            ROUND(AVG(t.rating), 2)             AS avg_track_rating,
            al.rating                           AS album_rating,
            ROUND(SUM(t.duration_sec)/60.0, 1) AS total_min
        FROM albums al
        JOIN artists a  ON a.id  = al.artist_id
        LEFT JOIN tracks t ON t.album_id = al.id
        GROUP BY al.id
        ORDER BY al.rating DESC
        LIMIT ?
    """, (limit,)).fetchall()


def highest_rated_tracks(conn, limit=15):
    """Tracks sorted by user rating."""
    return conn.execute("""
        SELECT
            t.title,
            a.name              AS artist,
            t.genre,
            t.rating,
            t.play_count,
            t.release_year
        FROM tracks t
        JOIN artists a ON a.id = t.artist_id
        WHERE t.rating IS NOT NULL
        ORDER BY t.rating DESC, t.play_count DESC
        LIMIT ?
    """, (limit,)).fetchall()


# ─────────────────────────────────────────────
#  LISTENING HISTORY & PATTERNS
# ─────────────────────────────────────────────

def listening_by_hour(conn):
    """When during the day do most plays happen?"""
    return conn.execute("""
        SELECT
            CAST(strftime('%H', played_at) AS INTEGER) AS hour,
            COUNT(*)                                    AS plays
        FROM play_history
        GROUP BY hour
        ORDER BY hour
    """).fetchall()


def listening_by_day_of_week(conn):
    """Plays per day of week (0=Sunday)."""
    return conn.execute("""
        SELECT
            CASE CAST(strftime('%w', played_at) AS INTEGER)
                WHEN 0 THEN 'Sunday'    WHEN 1 THEN 'Monday'
                WHEN 2 THEN 'Tuesday'   WHEN 3 THEN 'Wednesday'
                WHEN 4 THEN 'Thursday'  WHEN 5 THEN 'Friday'
                WHEN 6 THEN 'Saturday'
            END                         AS day_name,
            CAST(strftime('%w', played_at) AS INTEGER) AS day_num,
            COUNT(*)                    AS plays
        FROM play_history
        GROUP BY day_num
        ORDER BY day_num
    """).fetchall()


def monthly_listening_trend(conn):
    """Plays per month over the past year."""
    return conn.execute("""
        SELECT
            strftime('%Y-%m', played_at)    AS month,
            COUNT(*)                        AS plays,
            COUNT(DISTINCT track_id)        AS unique_tracks
        FROM play_history
        GROUP BY month
        ORDER BY month
    """).fetchall()


def listening_by_source(conn):
    """How tracks are being discovered/played."""
    return conn.execute("""
        SELECT
            source,
            COUNT(*)                        AS plays,
            COUNT(DISTINCT track_id)        AS unique_tracks,
            ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM play_history), 1) AS pct
        FROM play_history
        GROUP BY source
        ORDER BY plays DESC
    """).fetchall()


def recently_played(conn, limit=20):
    """Most recently played tracks."""
    return conn.execute("""
        SELECT
            ph.played_at,
            t.title,
            a.name      AS artist,
            t.genre,
            ph.source
        FROM play_history ph
        JOIN tracks  t ON t.id = ph.track_id
        JOIN artists a ON a.id = t.artist_id
        ORDER BY ph.played_at DESC
        LIMIT ?
    """, (limit,)).fetchall()


# ─────────────────────────────────────────────
#  PLAYLIST ANALYSIS
# ─────────────────────────────────────────────

def playlist_overview(conn):
    """Stats for every playlist."""
    return conn.execute("""
        SELECT
            p.name,
            p.is_public,
            COUNT(pt.id)                            AS track_count,
            ROUND(SUM(t.duration_sec)/60.0, 1)     AS total_min,
            ROUND(AVG(t.rating), 2)                 AS avg_rating,
            SUM(t.play_count)                       AS total_plays,
            p.created_date
        FROM playlists p
        LEFT JOIN playlist_tracks pt ON pt.playlist_id = p.id
        LEFT JOIN tracks t           ON t.id = pt.track_id
        GROUP BY p.id
        ORDER BY total_plays DESC
    """).fetchall()


def playlist_genre_breakdown(conn):
    """Genre distribution within each playlist."""
    return conn.execute("""
        SELECT
            p.name      AS playlist,
            t.genre,
            COUNT(*)    AS tracks
        FROM playlists p
        JOIN playlist_tracks pt ON pt.playlist_id = p.id
        JOIN tracks t           ON t.id = pt.track_id
        GROUP BY p.id, t.genre
        ORDER BY p.name, tracks DESC
    """).fetchall()


def tracks_in_most_playlists(conn, limit=10):
    """Tracks that appear in the most playlists."""
    return conn.execute("""
        SELECT
            t.title,
            a.name          AS artist,
            t.genre,
            t.rating,
            COUNT(pt.id)    AS playlist_count,
            t.play_count
        FROM tracks t
        JOIN artists       a  ON a.id  = t.artist_id
        JOIN playlist_tracks pt ON pt.track_id = t.id
        GROUP BY t.id
        ORDER BY playlist_count DESC, t.play_count DESC
        LIMIT ?
    """, (limit,)).fetchall()


# ─────────────────────────────────────────────
#  AUDIO FEATURES
# ─────────────────────────────────────────────

def bpm_distribution(conn):
    """Tracks grouped into BPM buckets."""
    return conn.execute("""
        SELECT
            CASE
                WHEN bpm < 70  THEN '< 70 (Very Slow)'
                WHEN bpm < 90  THEN '70–89 (Slow)'
                WHEN bpm < 110 THEN '90–109 (Moderate)'
                WHEN bpm < 130 THEN '110–129 (Upbeat)'
                WHEN bpm < 150 THEN '130–149 (Fast)'
                ELSE               '150+ (Very Fast)'
            END                     AS bpm_range,
            COUNT(*)                AS track_count,
            ROUND(AVG(bpm),1)       AS avg_bpm,
            ROUND(AVG(rating),2)    AS avg_rating,
            SUM(play_count)         AS total_plays
        FROM tracks
        WHERE bpm IS NOT NULL
        GROUP BY bpm_range
        ORDER BY MIN(bpm)
    """).fetchall()


def most_common_keys(conn):
    """Most common musical keys in the library."""
    return conn.execute("""
        SELECT
            key_sig,
            COUNT(*)                AS track_count,
            SUM(play_count)         AS total_plays,
            ROUND(AVG(rating), 2)   AS avg_rating
        FROM tracks
        WHERE key_sig IS NOT NULL
        GROUP BY key_sig
        ORDER BY track_count DESC
    """).fetchall()


def duration_analysis(conn):
    """Track length statistics."""
    return conn.execute("""
        SELECT
            CASE
                WHEN duration_sec < 120 THEN '< 2 min'
                WHEN duration_sec < 180 THEN '2–3 min'
                WHEN duration_sec < 240 THEN '3–4 min'
                WHEN duration_sec < 300 THEN '4–5 min'
                WHEN duration_sec < 420 THEN '5–7 min'
                ELSE                        '7+ min'
            END                         AS duration_bucket,
            COUNT(*)                    AS tracks,
            ROUND(AVG(play_count),1)    AS avg_plays,
            ROUND(AVG(rating),2)        AS avg_rating
        FROM tracks
        GROUP BY duration_bucket
        ORDER BY MIN(duration_sec)
    """).fetchall()


# ─────────────────────────────────────────────
#  DECADE & ERA ANALYSIS
# ─────────────────────────────────────────────

def tracks_by_decade(conn):
    """Tracks grouped by release decade."""
    return conn.execute("""
        SELECT
            (release_year / 10) * 10        AS decade,
            COUNT(*)                        AS tracks,
            SUM(play_count)                 AS total_plays,
            ROUND(AVG(rating), 2)           AS avg_rating,
            ROUND(AVG(duration_sec)/60.0,2) AS avg_duration_min
        FROM tracks
        WHERE release_year IS NOT NULL
        GROUP BY decade
        ORDER BY decade
    """).fetchall()


if __name__ == "__main__":
    with get_conn() as conn:
        s = library_summary(conn)
        print("\n=== LIBRARY SUMMARY ===")
        for k in s.keys():
            print(f"  {k:<25} {s[k]}")
