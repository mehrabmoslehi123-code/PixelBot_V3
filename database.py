import sqlite3
from pathlib import Path

DB_NAME = "pixelbot.db"


def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def create_tables():

    conn = get_db()
    cur = conn.cursor()

    # ==========================
    # Movies
    # ==========================

    cur.execute("""
    CREATE TABLE IF NOT EXISTS movies(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        title TEXT NOT NULL,

        genre TEXT,

        year TEXT,

        quality TEXT,

        duration TEXT,

        language TEXT,

        country TEXT,

        description TEXT,

        poster TEXT,

        file_id TEXT NOT NULL,

        start_code TEXT UNIQUE,

        downloads INTEGER DEFAULT 0,

        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

    )
    """)

    # ==========================
    # Users
    # ==========================

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users(

        user_id INTEGER PRIMARY KEY,

        first_name TEXT,

        username TEXT,

        joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

        last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP

    )
    """)

    # ==========================
    # Favorites
    # ==========================

    cur.execute("""
    CREATE TABLE IF NOT EXISTS favorites(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        user_id INTEGER,

        movie_id INTEGER,

        UNIQUE(user_id,movie_id)

    )
    """)

    conn.commit()
    conn.close()
# ==========================================
# Users
# ==========================================

def add_user(user_id, first_name, username):

    conn = get_db()
    cur = conn.cursor()

    cur.execute(
        """
        INSERT OR IGNORE INTO users(
            user_id,
            first_name,
            username
        )
        VALUES(?,?,?)
        """,
        (
            user_id,
            first_name,
            username
        )
    )

    conn.commit()
    conn.close()


# ==========================================
# Movies
# ==========================================

def add_movie(
    title,
    genre,
    year,
    quality,
    duration,
    language,
    country,
    description,
    poster,
    file_id,
    start_code
):

    conn = get_db()
    cur = conn.cursor()

    cur.execute(
        """
        INSERT INTO movies(

            title,
            genre,
            year,
            quality,
            duration,
            language,
            country,
            description,
            poster,
            file_id,
            start_code

        )

        VALUES(?,?,?,?,?,?,?,?,?,?,?)

        """,
        (
            title,
            genre,
            year,
            quality,
            duration,
            language,
            country,
            description,
            poster,
            file_id,
            start_code
        )
    )

    conn.commit()
    conn.close()


def get_movie(movie_id):

    conn = get_db()
    cur = conn.cursor()

    cur.execute(
        "SELECT * FROM movies WHERE id=?",
        (movie_id,)
    )

    movie = cur.fetchone()

    conn.close()

    return movie


def get_movies():

    conn = get_db()
    cur = conn.cursor()

    cur.execute(
        "SELECT * FROM movies ORDER BY id DESC"
    )

    movies = cur.fetchall()

    conn.close()

    return movies
# ==========================================
# Search
# ==========================================

def search_movies(keyword):

    conn = get_db()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT *
        FROM movies
        WHERE title LIKE ?
        ORDER BY title
        """,
        (f"%{keyword}%",)
    )

    movies = cur.fetchall()

    conn.close()

    return movies


# ==========================================
# Delete Movie
# ==========================================

def delete_movie(movie_id):

    conn = get_db()
    cur = conn.cursor()

    cur.execute(
        "DELETE FROM movies WHERE id=?",
        (movie_id,)
    )

    conn.commit()
    conn.close()


# ==========================================
# Downloads
# ==========================================

def update_downloads(movie_id):

    conn = get_db()
    cur = conn.cursor()

    cur.execute(
        """
        UPDATE movies
        SET downloads = downloads + 1
        WHERE id=?
        """,
        (movie_id,)
    )

    conn.commit()
    conn.close()


# ==========================================
# Favorites
# ==========================================

def add_favorite(user_id, movie_id):

    conn = get_db()
    cur = conn.cursor()

    cur.execute(
        """
        INSERT OR IGNORE INTO favorites(
            user_id,
            movie_id
        )
        VALUES(?,?)
        """,
        (user_id, movie_id)
    )

    conn.commit()
    conn.close()


def get_favorites(user_id):

    conn = get_db()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT movies.*

        FROM favorites

        JOIN movies
        ON favorites.movie_id = movies.id

        WHERE favorites.user_id=?
        """,
        (user_id,)
    )

    movies = cur.fetchall()

    conn.close()

    return movies
# ==========================================
# Update Movie
# ==========================================

def update_movie(movie_id, **kwargs):

    if not kwargs:
        return

    conn = get_db()
    cur = conn.cursor()

    fields = []
    values = []

    for key, value in kwargs.items():
        fields.append(f"{key}=?")
        values.append(value)

    values.append(movie_id)

    cur.execute(
        f"""
        UPDATE movies
        SET {",".join(fields)}
        WHERE id=?
        """,
        values
    )

    conn.commit()
    conn.close()


# ==========================================
# Random Movie
# ==========================================

def get_random_movie():

    conn = get_db()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT *
        FROM movies
        ORDER BY RANDOM()
        LIMIT 1
        """
    )

    movie = cur.fetchone()

    conn.close()

    return movie


# ==========================================
# Statistics
# ==========================================

def get_stats():

    conn = get_db()
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) FROM users")
    users = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM movies")
    movies = cur.fetchone()[0]

    cur.execute("SELECT SUM(downloads) FROM movies")
    downloads = cur.fetchone()[0]

    if downloads is None:
        downloads = 0

    conn.close()

    return {
        "users": users,
        "movies": movies,
        "downloads": downloads,
    }