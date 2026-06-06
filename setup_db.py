"""
setup_db.py — Creates and seeds the music library SQLite database.
Run this first: python setup_db.py
"""

import sqlite3
import random
from datetime import datetime, timedelta
from pathlib import Path

DB_PATH = Path("data/music.db")


def get_conn():
    DB_PATH.parent.mkdir(exist_ok=True)
    return sqlite3.connect(DB_PATH)


def create_tables(conn):
    conn.executescript("""
        -- Artists
        CREATE TABLE IF NOT EXISTS artists (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT NOT NULL UNIQUE,
            genre       TEXT,
            country     TEXT,
            formed_year INTEGER,
            is_active   INTEGER NOT NULL DEFAULT 1
        );

        -- Albums
        CREATE TABLE IF NOT EXISTS albums (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            title        TEXT NOT NULL,
            artist_id    INTEGER NOT NULL REFERENCES artists(id),
            release_year INTEGER,
            genre        TEXT,
            label        TEXT,
            total_tracks INTEGER,
            rating       REAL CHECK(rating BETWEEN 1 AND 10)
        );

        -- Tracks
        CREATE TABLE IF NOT EXISTS tracks (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            title        TEXT NOT NULL,
            artist_id    INTEGER NOT NULL REFERENCES artists(id),
            album_id     INTEGER REFERENCES albums(id),
            duration_sec INTEGER NOT NULL,
            track_number INTEGER,
            genre        TEXT,
            bpm          INTEGER,
            key_sig      TEXT,
            release_year INTEGER,
            play_count   INTEGER NOT NULL DEFAULT 0,
            rating       REAL CHECK(rating BETWEEN 1 AND 10),
            added_date   TEXT NOT NULL DEFAULT (date('now'))
        );

        -- Playlists
        CREATE TABLE IF NOT EXISTS playlists (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            name         TEXT NOT NULL UNIQUE,
            description  TEXT,
            created_date TEXT NOT NULL DEFAULT (date('now')),
            is_public    INTEGER NOT NULL DEFAULT 1
        );

        -- Playlist tracks (junction)
        CREATE TABLE IF NOT EXISTS playlist_tracks (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            playlist_id  INTEGER NOT NULL REFERENCES playlists(id),
            track_id     INTEGER NOT NULL REFERENCES tracks(id),
            position     INTEGER NOT NULL,
            added_date   TEXT NOT NULL DEFAULT (date('now')),
            UNIQUE(playlist_id, track_id)
        );

        -- Play history
        CREATE TABLE IF NOT EXISTS play_history (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            track_id     INTEGER NOT NULL REFERENCES tracks(id),
            played_at    TEXT NOT NULL DEFAULT (datetime('now')),
            source       TEXT CHECK(source IN ('library','playlist','radio','search'))
        );
    """)
    conn.commit()
    print("✅  Tables created.")


def seed_data(conn):
    cur = conn.cursor()
    random.seed(7)

    # ── Artists ──────────────────────────────────────────────────────────────
    artists = [
        ("The Midnight",       "Synthwave",      "USA",       2012, 1),
        ("Daft Punk",          "Electronic",     "France",    1993, 0),
        ("Fleetwood Mac",      "Rock",           "UK",        1967, 1),
        ("Tame Impala",        "Psychedelic Rock","Australia",2007, 1),
        ("Kendrick Lamar",     "Hip-Hop",        "USA",       2004, 1),
        ("Billie Eilish",      "Indie Pop",      "USA",       2015, 1),
        ("Arctic Monkeys",     "Indie Rock",     "UK",        2002, 1),
        ("Nujabes",            "Lo-fi Hip-Hop",  "Japan",     1998, 0),
        ("Boards of Canada",   "Ambient",        "UK",        1986, 1),
        ("Massive Attack",     "Trip-Hop",       "UK",        1988, 1),
        ("FKA Twigs",          "Art Pop",        "UK",        2011, 1),
        ("Radiohead",          "Alternative",    "UK",        1985, 1),
        ("Frank Ocean",        "R&B",            "USA",       2009, 1),
        ("Bon Iver",           "Indie Folk",     "USA",       2006, 1),
        ("Tycho",              "Ambient",        "USA",       2002, 1),
    ]
    cur.executemany(
        "INSERT OR IGNORE INTO artists(name,genre,country,formed_year,is_active) VALUES(?,?,?,?,?)",
        artists
    )
    conn.commit()
    art = {r[0]: r[1] for r in cur.execute("SELECT name,id FROM artists")}

    # ── Albums ───────────────────────────────────────────────────────────────
    albums = [
        ("Endless Summer",        art["The Midnight"],     2016, "Synthwave",       "Counter Records",   8,  8.5),
        ("Monsters",              art["The Midnight"],     2022, "Synthwave",       "Counter Records",  12,  9.0),
        ("Random Access Memories",art["Daft Punk"],        2013, "Electronic",      "Columbia",          13,  9.5),
        ("Discovery",             art["Daft Punk"],        2001, "Electronic",      "Virgin",            14,  9.2),
        ("Rumours",               art["Fleetwood Mac"],    1977, "Rock",            "Warner",            11,  9.8),
        ("Tusk",                  art["Fleetwood Mac"],    1979, "Rock",            "Warner",            20,  7.9),
        ("Currents",              art["Tame Impala"],      2015, "Psychedelic Rock","Modular",           13,  9.1),
        ("Innerspeaker",          art["Tame Impala"],      2010, "Psychedelic Rock","Modular",           11,  8.6),
        ("To Pimp a Butterfly",   art["Kendrick Lamar"],   2015, "Hip-Hop",         "Aftermath",         16,  9.7),
        ("DAMN.",                 art["Kendrick Lamar"],   2017, "Hip-Hop",         "Aftermath",         14,  9.3),
        ("When We All Fall Asleep",art["Billie Eilish"],   2019, "Indie Pop",       "Interscope",        13,  8.4),
        ("Happier Than Ever",     art["Billie Eilish"],    2021, "Indie Pop",       "Interscope",        16,  8.1),
        ("AM",                    art["Arctic Monkeys"],   2013, "Indie Rock",      "Domino",            12,  9.0),
        ("Whatever People Say",   art["Arctic Monkeys"],   2006, "Indie Rock",      "Domino",            13,  8.8),
        ("Modal Soul",            art["Nujabes"],          2005, "Lo-fi Hip-Hop",   "Hydeout",           14,  9.4),
        ("Music Has the Right",   art["Boards of Canada"], 1996, "Ambient",         "Skam",              18,  9.3),
        ("Mezzanine",             art["Massive Attack"],   1998, "Trip-Hop",        "Virgin",            11,  9.5),
        ("Blonde",                art["Frank Ocean"],      2016, "R&B",             "Boys Don't Cry",    17,  9.6),
        ("For Emma, Forever Ago", art["Bon Iver"],         2008, "Indie Folk",      "Jagjaguwar",         9,  9.0),
        ("Dive",                  art["Tycho"],            2011, "Ambient",         "Ghostly",           10,  8.7),
    ]
    cur.executemany(
        "INSERT OR IGNORE INTO albums(title,artist_id,release_year,genre,label,total_tracks,rating) VALUES(?,?,?,?,?,?,?)",
        albums
    )
    conn.commit()
    alb = {r[0]: r[1] for r in cur.execute("SELECT title,id FROM albums")}

    # ── Tracks ───────────────────────────────────────────────────────────────
    tracks_data = [
        # (title, artist, album, dur_sec, track_num, genre, bpm, key, year, plays, rating)
        ("Sunset",            "The Midnight", "Endless Summer",         242, 1,  "Synthwave",       118, "A",  2016, 312, 9.0),
        ("Memories",          "The Midnight", "Endless Summer",         198, 2,  "Synthwave",       105, "C",  2016, 278, 8.5),
        ("Crystalline",       "The Midnight", "Monsters",               227, 1,  "Synthwave",       112, "F",  2022, 190, 8.8),
        ("Avalanche",         "The Midnight", "Monsters",               253, 3,  "Synthwave",       120, "G",  2022, 145, 8.2),
        ("Get Lucky",         "Daft Punk",    "Random Access Memories", 248, 8,  "Electronic",      116, "B",  2013, 891, 9.2),
        ("Lose Yourself",     "Daft Punk",    "Random Access Memories", 292, 4,  "Electronic",      100, "D",  2013, 654, 8.8),
        ("Instant Crush",     "Daft Punk",    "Random Access Memories", 337, 7,  "Electronic",       97, "A",  2013, 502, 8.9),
        ("One More Time",     "Daft Punk",    "Discovery",              320, 1,  "Electronic",      123, "F#", 2001, 1204,9.5),
        ("Harder Better",     "Daft Punk",    "Discovery",              224, 3,  "Electronic",      123, "G",  2001, 987, 9.1),
        ("Digital Love",      "Daft Punk",    "Discovery",              301, 6,  "Electronic",      123, "E",  2001, 876, 9.3),
        ("The Chain",         "Fleetwood Mac","Rumours",                271, 4,  "Rock",             78, "Am", 1977, 1456,9.8),
        ("Go Your Own Way",   "Fleetwood Mac","Rumours",                217, 1,  "Rock",            136, "F",  1977, 1102,9.5),
        ("Dreams",            "Fleetwood Mac","Rumours",                257, 2,  "Rock",             97, "F",  1977, 1389,9.7),
        ("Gold Dust Woman",   "Fleetwood Mac","Rumours",                299, 11, "Rock",             73, "C",  1977, 678, 9.0),
        ("The Less I Know",   "Tame Impala",  "Currents",              216, 7,  "Psychedelic Rock", 104,"F#", 2015, 1023,9.4),
        ("Let It Happen",     "Tame Impala",  "Currents",              467, 1,  "Psychedelic Rock",  93,"A",  2015, 845, 9.2),
        ("Eventually",        "Tame Impala",  "Currents",              312, 9,  "Psychedelic Rock",  80,"D",  2015, 567, 8.8),
        ("Solitude Is Bliss", "Tame Impala",  "Innerspeaker",          234, 1,  "Psychedelic Rock", 115,"E",  2010, 432, 8.5),
        ("Alright",           "Kendrick Lamar","To Pimp a Butterfly",  219, 7,  "Hip-Hop",          94, "D",  2015, 789, 9.5),
        ("King Kunta",        "Kendrick Lamar","To Pimp a Butterfly",  234, 4,  "Hip-Hop",          97, "Bb", 2015, 645, 9.2),
        ("HUMBLE.",           "Kendrick Lamar","DAMN.",                177, 8,  "Hip-Hop",          75, "C",  2017, 1102,9.4),
        ("DNA.",              "Kendrick Lamar","DAMN.",                185, 1,  "Hip-Hop",         120, "Am", 2017, 834, 9.1),
        ("bad guy",           "Billie Eilish","When We All Fall Asleep",194,2,  "Indie Pop",        135, "Gm", 2019, 1567,9.0),
        ("everything i wanted","Billie Eilish","When We All Fall Asleep",245,11,"Indie Pop",         70, "Eb", 2019, 892, 8.7),
        ("Happier Than Ever", "Billie Eilish","Happier Than Ever",     295, 14, "Indie Pop",         70, "Ab", 2021, 734, 8.9),
        ("R U OK",            "Billie Eilish","Happier Than Ever",     161, 2,  "Indie Pop",        100, "F",  2021, 412, 7.8),
        ("Do I Wanna Know?",  "Arctic Monkeys","AM",                   272, 1,  "Indie Rock",        85, "Gm", 2013, 1234,9.5),
        ("R U Mine?",         "Arctic Monkeys","AM",                   201, 2,  "Indie Rock",       151, "B",  2013, 978, 9.2),
        ("Why'd You Only",    "Arctic Monkeys","AM",                   202, 5,  "Indie Rock",       167, "E",  2013, 754, 8.9),
        ("I Bet You Look",    "Arctic Monkeys","Whatever People Say",  170, 1,  "Indie Rock",       167, "E",  2006, 901, 9.0),
        ("Featherstone",      "Nujabes",      "Modal Soul",            214, 3,  "Lo-fi Hip-Hop",    84, "F",  2005, 678, 9.2),
        ("Luv(sic) Pt2",      "Nujabes",      "Modal Soul",            368, 7,  "Lo-fi Hip-Hop",    88, "Dm", 2005, 812, 9.5),
        ("Reflection Eternal","Nujabes",      "Modal Soul",            248, 1,  "Lo-fi Hip-Hop",    80, "Am", 2005, 567, 9.0),
        ("Roygbiv",           "Boards of Canada","Music Has the Right",168, 9,  "Ambient",           95, "D",  1996, 489, 9.1),
        ("Aquarius",          "Boards of Canada","Music Has the Right",383, 1,  "Ambient",           98, "A",  1996, 356, 9.3),
        ("Teardrop",          "Massive Attack","Mezzanine",            330, 4,  "Trip-Hop",          92, "Dm", 1998, 1123,9.6),
        ("Angel",             "Massive Attack","Mezzanine",            369, 7,  "Trip-Hop",          66, "Am", 1998, 834, 9.3),
        ("Ribs",              "Frank Ocean",  "Blonde",                213, 5,  "R&B",               70, "Db", 2016, 756, 9.2),
        ("Nights",            "Frank Ocean",  "Blonde",                307, 11, "R&B",              135, "Bb", 2016, 891, 9.5),
        ("Skinny Love",       "Bon Iver",     "For Emma, Forever Ago", 213, 5,  "Indie Folk",        96, "Ab", 2008, 678, 9.1),
        ("Holocene",          "Bon Iver",     "For Emma, Forever Ago", 325, 7,  "Indie Folk",        76, "Db", 2008, 567, 9.0),
        ("Awake",             "Tycho",        "Dive",                  262, 3,  "Ambient",           90, "E",  2011, 423, 8.8),
        ("A Walk",            "Tycho",        "Dive",                  283, 5,  "Ambient",           85, "G",  2011, 389, 8.6),
    ]

    base_date = datetime.now() - timedelta(days=365)
    for t in tracks_data:
        title, artist, album, dur, tnum, genre, bpm, key, year, plays, rating = t
        added = (base_date + timedelta(days=random.randint(0, 300))).strftime("%Y-%m-%d")
        cur.execute("""
            INSERT OR IGNORE INTO tracks
              (title,artist_id,album_id,duration_sec,track_number,genre,bpm,key_sig,release_year,play_count,rating,added_date)
            VALUES(?,?,?,?,?,?,?,?,?,?,?,?)
        """, (title, art[artist], alb[album], dur, tnum, genre, bpm, key, year, plays, rating, added))
    conn.commit()

    # ── Playlists ─────────────────────────────────────────────────────────────
    playlists = [
        ("Late Night Drive",   "Smooth tracks for driving at night",           1),
        ("Morning Focus",      "Calm, instrumental music for deep work",        1),
        ("Workout Mode",       "High-energy tracks to push through the burn",   1),
        ("Chill Sundays",      "Relaxed vibes for lazy Sunday afternoons",      1),
        ("All-Time Favourites","Personal hall-of-fame tracks",                  1),
        ("Discovery Queue",    "New finds to explore",                          0),
        ("Dinner Party",       "Sophisticated background music for guests",     1),
    ]
    cur.executemany(
        "INSERT OR IGNORE INTO playlists(name,description,is_public) VALUES(?,?,?)",
        playlists
    )
    conn.commit()
    pl = {r[0]: r[1] for r in cur.execute("SELECT name,id FROM playlists")}
    tr = {r[0]: r[1] for r in cur.execute("SELECT title,id FROM tracks")}

    # ── Playlist tracks ───────────────────────────────────────────────────────
    playlist_assignments = {
        "Late Night Drive": [
            "Sunset","Memories","Crystalline","Digital Love","The Less I Know",
            "Eventually","Featherstone","Luv(sic) Pt2","Teardrop","Nights","Awake","A Walk",
        ],
        "Morning Focus": [
            "Roygbiv","Aquarius","Featherstone","Reflection Eternal","Awake","A Walk",
            "Luv(sic) Pt2","Angel","Holocene","Skinny Love",
        ],
        "Workout Mode": [
            "One More Time","Harder Better","Get Lucky","HUMBLE.","DNA.","R U Mine?",
            "I Bet You Look","Why'd You Only","King Kunta","bad guy","Avalanche","Do I Wanna Know?",
        ],
        "Chill Sundays": [
            "Memories","Featherstone","Holocene","Skinny Love","Aquarius","Roygbiv",
            "everything i wanted","Ribs","Eventually","Gold Dust Woman",
        ],
        "All-Time Favourites": [
            "The Chain","Dreams","Go Your Own Way","One More Time","Digital Love",
            "The Less I Know","Do I Wanna Know?","Teardrop","Luv(sic) Pt2","Alright",
            "HUMBLE.","bad guy","Nights","Happier Than Ever",
        ],
        "Discovery Queue": [
            "FKA Twigs" if False else "Avalanche","Crystalline","R U OK","Solitude Is Bliss","Angel",
        ],
        "Dinner Party": [
            "Get Lucky","Instant Crush","Digital Love","Dreams","Gold Dust Woman",
            "Featherstone","Teardrop","Nights","Holocene","A Walk","Awake",
        ],
    }

    added_base = datetime.now() - timedelta(days=200)
    for pl_name, track_list in playlist_assignments.items():
        for pos, track_title in enumerate(track_list, 1):
            if track_title in tr:
                added = (added_base + timedelta(days=random.randint(0,180))).strftime("%Y-%m-%d")
                cur.execute("""
                    INSERT OR IGNORE INTO playlist_tracks(playlist_id,track_id,position,added_date)
                    VALUES(?,?,?,?)
                """, (pl[pl_name], tr[track_title], pos, added))
    conn.commit()

    # ── Play history (past 12 months) ─────────────────────────────────────────
    track_ids = [r[0] for r in cur.execute("SELECT id FROM tracks")]
    sources   = ["library","playlist","radio","search"]
    weights   = [0.4, 0.4, 0.1, 0.1]
    history   = []
    base_play = datetime.now() - timedelta(days=365)

    for _ in range(1200):
        tid  = random.choice(track_ids)
        src  = random.choices(sources, weights)[0]
        days = random.randint(0, 364)
        hour = random.randint(6, 23)
        mins = random.randint(0, 59)
        played_at = (base_play + timedelta(days=days, hours=hour, minutes=mins)).strftime("%Y-%m-%d %H:%M:%S")
        history.append((tid, played_at, src))

    cur.executemany(
        "INSERT INTO play_history(track_id,played_at,source) VALUES(?,?,?)",
        history
    )
    conn.commit()
    print(f"✅  Seeded {len(artists)} artists, {len(albums)} albums, {len(tracks_data)} tracks, "
          f"{len(playlists)} playlists, {len(history)} play history entries.")


if __name__ == "__main__":
    print("🎵  Setting up music library database...")
    with get_conn() as conn:
        create_tables(conn)
        seed_data(conn)
    print(f"\n🗄️   Database ready at: {DB_PATH.resolve()}")
