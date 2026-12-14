
import sqlite3
import secrets
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "instagenie.db"


def connect():
    con = sqlite3.connect(DB_PATH)
    con.execute("PRAGMA foreign_keys = ON")
    return con


def create_tables():
    con = connect()

    try:
        cur = con.cursor()

        # Tabel utilizatori
        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                birth_date TEXT NOT NULL,
                password TEXT NOT NULL,
                share_token TEXT
            )
        """)

        # Tabel colecții
        cur.execute("""
            CREATE TABLE IF NOT EXISTS wishlists (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id)
                    REFERENCES users(id) ON DELETE CASCADE
            )
        """)

        # Tabel produse
        cur.execute("""
            CREATE TABLE IF NOT EXISTS wishlist_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                image_url TEXT NOT NULL,
                product_url TEXT NOT NULL,
                wishlist_id INTEGER,
                price TEXT DEFAULT '',
                description TEXT DEFAULT '',
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)

        # Tabel interacțiuni
        cur.execute("""
            CREATE TABLE IF NOT EXISTS wishlist_interactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                status TEXT NOT NULL
                    CHECK (status IN ('planned', 'bought')),
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(product_id, user_id),
                FOREIGN KEY (product_id)
                    REFERENCES wishlist_items(id) ON DELETE CASCADE,
                FOREIGN KEY (user_id)
                    REFERENCES users(id) ON DELETE CASCADE
            )
        """)

        # Migrare baze de date existente
        columns = {
            row[1]
            for row in cur.execute("PRAGMA table_info(users)").fetchall()
        }
        if "share_token" not in columns:
            cur.execute("ALTER TABLE users ADD COLUMN share_token TEXT")

        columns = {
            row[1]
            for row in cur.execute(
                "PRAGMA table_info(wishlist_items)"
            ).fetchall()
        }

        if "wishlist_id" not in columns:
            cur.execute(
                "ALTER TABLE wishlist_items ADD COLUMN wishlist_id INTEGER"
            )

        if "price" not in columns:
            cur.execute(
                "ALTER TABLE wishlist_items ADD COLUMN price TEXT DEFAULT ''"
            )

        if "description" not in columns:
            cur.execute(
                "ALTER TABLE wishlist_items ADD COLUMN description TEXT DEFAULT ''"
            )

        # Token unic pentru fiecare utilizator
        users = cur.execute(
            "SELECT id FROM users WHERE share_token IS NULL OR share_token = ''"
        ).fetchall()

        for (user_id,) in users:
            token = secrets.token_urlsafe(16)
            cur.execute(
                "UPDATE users SET share_token = ? WHERE id = ?",
                (token, user_id)
            )

        cur.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS idx_users_share_token
            ON users(share_token)
        """)

        # Păstrăm doar ultima interacțiune "bought"
        # pentru fiecare produs, înainte de indexul unic.
        cur.execute("""
            DELETE FROM wishlist_interactions
            WHERE status = 'bought'
            AND id NOT IN (
                SELECT MAX(id)
                FROM wishlist_interactions
                WHERE status = 'bought'
                GROUP BY product_id
            )
        """)

        cur.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS idx_one_buyer_per_product
            ON wishlist_interactions(product_id)
            WHERE status = 'bought'
        """)

        con.commit()

    except Exception:
        con.rollback()
        raise

    finally:
        con.close()


if __name__ == "__main__":
    create_tables()
    print("Baza de date InstaGenie este pregătită.")
