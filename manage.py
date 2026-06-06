"""
manage.py — Interactive CLI for the music library.
Usage: python manage.py
"""

from datetime import datetime
from queries import get_conn, library_summary, top_tracks, playlist_overview


def prompt(msg, default=None):
    suffix = f" [{default}]" if default is not None else ""
    val = input(f"  {msg}{suffix}: ").strip()
    return val if val else default

def confirm(msg):
    return input(f"  {msg} (y/n): ").strip().lower() == "y"

def hr(): print("─" * 62)

def menu(title, options):
    print(f"\n{'─'*62}\n  {title}\n{'─'*62}")
    for i, o in enumerate(options, 1):
        print(f"  {i}. {o}")
    print("  0. Back / Exit\n" + "─"*62)
    try:   return int(input("  Choice: ").strip())
    except: return -1


# ── Tracks ────────────────────────────────────────────────────────────────────

def add_track(conn):
    print("\n  ── Add Track ──")
    artists = conn.execute("SELECT id,name FROM artists ORDER BY name").fetchall()
    print("  Artists:")
    for a in artists: print(f"    {a['id']}. {a['name']}")
    artist_id = int(prompt("Artist ID"))

    albums = conn.execute("SELECT id,title FROM albums WHERE artist_id=?", (artist_id,)).fetchall()
    album_id = None
    if albums:
        print("  Albums:")
        for al in albums: print(f"    {al['id']}. {al['title']}")
        album_id = prompt("Album ID (or leave blank)")
        album_id = int(album_id) if album_id else None

    title   = prompt("Track title")
    mins    = float(prompt("Duration (minutes)", 3.5))
    dur_sec = int(mins * 60)
    genre   = prompt("Genre")
    bpm     = prompt("BPM (optional)", "")
    key_sig = prompt("Key signature (optional)", "")
    year    = prompt("Release year (optional)", "")
    rating  = prompt("Your rating 1–10 (optional)", "")

    if confirm(f"Add '{title}' by {conn.execute('SELECT name FROM artists WHERE id=?',(artist_id,)).fetchone()[0]}?"):
        conn.execute("""
            INSERT INTO tracks(title,artist_id,album_id,duration_sec,genre,bpm,key_sig,release_year,rating,added_date)
            VALUES(?,?,?,?,?,?,?,?,?,?)
        """, (title, artist_id, album_id, dur_sec, genre or None,
              int(bpm) if bpm else None,
              key_sig or None,
              int(year) if year else None,
              float(rating) if rating else None,
              datetime.now().strftime("%Y-%m-%d")))
        conn.commit()
        print("  ✅  Track added.")


def log_play(conn):
    print("\n  ── Log a Play ──")
    term = prompt("Search track title")
    rows = conn.execute("""
        SELECT t.id, t.title, a.name AS artist FROM tracks t
        JOIN artists a ON a.id = t.artist_id
        WHERE LOWER(t.title) LIKE ?
        LIMIT 10
    """, (f"%{term.lower()}%",)).fetchall()
    if not rows: print("  No tracks found."); return
    for r in rows: print(f"    {r['id']}. {r['title']} — {r['artist']}")
    tid = int(prompt("Track ID"))
    source = prompt("Source (library/playlist/radio/search)", "library")
    conn.execute(
        "INSERT INTO play_history(track_id,played_at,source) VALUES(?,?,?)",
        (tid, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), source)
    )
    conn.execute("UPDATE tracks SET play_count = play_count + 1 WHERE id=?", (tid,))
    conn.commit()
    print("  ✅  Play logged.")


def rate_track(conn):
    term = prompt("Search track title")
    rows = conn.execute("""
        SELECT t.id, t.title, a.name AS artist, t.rating FROM tracks t
        JOIN artists a ON a.id = t.artist_id
        WHERE LOWER(t.title) LIKE ? LIMIT 10
    """, (f"%{term.lower()}%",)).fetchall()
    if not rows: print("  No tracks found."); return
    for r in rows:
        print(f"    {r['id']}. {r['title']} — {r['artist']}  (current rating: {r['rating'] or 'unrated'})")
    tid    = int(prompt("Track ID"))
    rating = float(prompt("New rating (1–10)"))
    conn.execute("UPDATE tracks SET rating=? WHERE id=?", (rating, tid))
    conn.commit()
    print("  ✅  Rating updated.")


def search_tracks(conn):
    term = prompt("Search (title / artist / genre)")
    rows = conn.execute("""
        SELECT t.title, a.name AS artist, t.genre, t.play_count, t.rating,
               ROUND(t.duration_sec/60.0,1) AS dur_min
        FROM tracks t JOIN artists a ON a.id=t.artist_id
        WHERE LOWER(t.title)  LIKE ?
           OR LOWER(a.name)   LIKE ?
           OR LOWER(t.genre)  LIKE ?
        ORDER BY t.play_count DESC LIMIT 20
    """, (f"%{term.lower()}%",)*3).fetchall()
    if not rows: print("  No results."); return
    print(f"\n  {'Title':<28}  {'Artist':<20}  {'Genre':<18}  {'Plays':>5}  {'★':>4}  {'Min':>4}")
    hr()
    for r in rows:
        print(f"  {r['title']:<28}  {r['artist']:<20}  {r['genre']:<18}  "
              f"{r['play_count']:>5}  {r['rating'] or '—':>4}  {r['dur_min']:>4}")


# ── Playlists ─────────────────────────────────────────────────────────────────

def create_playlist(conn):
    name = prompt("Playlist name")
    desc = prompt("Description (optional)", "")
    pub  = 1 if prompt("Public? (y/n)", "y").lower() == "y" else 0
    if confirm(f"Create playlist '{name}'?"):
        conn.execute(
            "INSERT INTO playlists(name,description,is_public,created_date) VALUES(?,?,?,?)",
            (name, desc or None, pub, datetime.now().strftime("%Y-%m-%d"))
        )
        conn.commit()
        print("  ✅  Playlist created.")


def add_to_playlist(conn):
    pls = conn.execute("SELECT id,name FROM playlists ORDER BY name").fetchall()
    print("\n  Playlists:")
    for p in pls: print(f"    {p['id']}. {p['name']}")
    pl_id = int(prompt("Playlist ID"))

    term = prompt("Search track title")
    rows = conn.execute("""
        SELECT t.id, t.title, a.name AS artist FROM tracks t
        JOIN artists a ON a.id=t.artist_id
        WHERE LOWER(t.title) LIKE ? LIMIT 10
    """, (f"%{term.lower()}%",)).fetchall()
    if not rows: print("  No tracks found."); return
    for r in rows: print(f"    {r['id']}. {r['title']} — {r['artist']}")
    tid = int(prompt("Track ID"))

    pos = conn.execute(
        "SELECT COALESCE(MAX(position),0)+1 FROM playlist_tracks WHERE playlist_id=?", (pl_id,)
    ).fetchone()[0]

    try:
        conn.execute(
            "INSERT INTO playlist_tracks(playlist_id,track_id,position,added_date) VALUES(?,?,?,?)",
            (pl_id, tid, pos, datetime.now().strftime("%Y-%m-%d"))
        )
        conn.commit()
        print("  ✅  Track added to playlist.")
    except Exception:
        print("  ⚠️  Track may already be in that playlist.")


def view_playlist(conn):
    pls = conn.execute("SELECT id,name FROM playlists ORDER BY name").fetchall()
    print("\n  Playlists:")
    for p in pls: print(f"    {p['id']}. {p['name']}")
    pl_id = int(prompt("Playlist ID"))
    rows = conn.execute("""
        SELECT pt.position, t.title, a.name AS artist, t.genre,
               ROUND(t.duration_sec/60.0,1) AS dur_min, t.rating
        FROM playlist_tracks pt
        JOIN tracks  t ON t.id = pt.track_id
        JOIN artists a ON a.id = t.artist_id
        WHERE pt.playlist_id = ?
        ORDER BY pt.position
    """, (pl_id,)).fetchall()
    pl_name = conn.execute("SELECT name FROM playlists WHERE id=?", (pl_id,)).fetchone()[0]
    print(f"\n  ▶  {pl_name}  ({len(rows)} tracks)\n")
    print(f"  {'#':>3}  {'Title':<28}  {'Artist':<20}  {'Genre':<18}  {'Min':>4}  {'★':>4}")
    hr()
    for r in rows:
        print(f"  {r['position']:>3}  {r['title']:<28}  {r['artist']:<20}  "
              f"{r['genre']:<18}  {r['dur_min']:>4}  {r['rating'] or '—':>4}")


# ── Artists & Albums ──────────────────────────────────────────────────────────

def add_artist(conn):
    name  = prompt("Artist / band name")
    genre = prompt("Genre")
    country = prompt("Country")
    year  = prompt("Year formed", "")
    if confirm(f"Add artist '{name}'?"):
        conn.execute(
            "INSERT OR IGNORE INTO artists(name,genre,country,formed_year) VALUES(?,?,?,?)",
            (name, genre, country, int(year) if year else None)
        )
        conn.commit()
        print("  ✅  Artist added.")


def quick_snapshot(conn):
    s = library_summary(conn)
    total_sec = s["total_duration_sec"] or 0
    h = total_sec // 3600; m = (total_sec % 3600) // 60
    print(f"""
  ┌────────────────────────────────────────────────┐
  │           🎵 MUSIC LIBRARY SNAPSHOT            │
  ├────────────────────────────────────────────────┤
  │  Artists            {str(s['total_artists']):>26} │
  │  Albums             {str(s['total_albums']):>26} │
  │  Tracks             {str(s['total_tracks']):>26} │
  │  Playlists          {str(s['total_playlists']):>26} │
  │  Library duration   {f'{h}h {m:02d}m':>26} │
  │  Avg track rating   {f"{s['avg_track_rating']} / 10":>26} │
  │  Total plays        {f"{s['total_plays']:,}":>26} │
  └────────────────────────────────────────────────┘""")


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    print("\n" + "═"*62)
    print("   🎵 MUSIC LIBRARY MANAGER")
    print("═"*62)

    with get_conn() as conn:
        while True:
            choice = menu("MAIN MENU", [
                "Search tracks",
                "Add track",
                "Log a play",
                "Rate a track",
                "View playlist",
                "Add track to playlist",
                "Create playlist",
                "Add artist",
                "Quick: library snapshot",
                "Run full analysis  (calls analyze.py)",
            ])
            if choice == 0:
                print("\n  Goodbye! 🎶\n"); break
            elif choice == 1:  search_tracks(conn)
            elif choice == 2:  add_track(conn)
            elif choice == 3:  log_play(conn)
            elif choice == 4:  rate_track(conn)
            elif choice == 5:  view_playlist(conn)
            elif choice == 6:  add_to_playlist(conn)
            elif choice == 7:  create_playlist(conn)
            elif choice == 8:  add_artist(conn)
            elif choice == 9:  quick_snapshot(conn)
            elif choice == 10:
                import analyze; analyze.run_all()
            else:
                print("  Invalid choice.")


if __name__ == "__main__":
    main()
