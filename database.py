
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
    cur = con.cursor()

    try:
        # 1. Tabelul utilizatorilor
        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                birth_date TEXT NOT NULL,
                password TEXT NOT NULL
            )
        """)

        # 2. Migrare: cod unic de distribuire
        user_columns = [
            row[1]
            for row in cur.execute(
                "PRAGMA table_info(users)"
            ).fetchall()
        ]

        if "share_token" not in user_columns:
            cur.execute("""
                ALTER TABLE users
                ADD COLUMN share_token TEXT
            """)

        cur.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS idx_users_share_token
            ON users(share_token)
        """)

        # Generăm coduri pentru utilizatorii existenți
        users_without_token = cur.execute("""
            SELECT id
            FROM users
            WHERE share_token IS NULL OR share_token = ''
        """).fetchall()

        for user in users_without_token:
            token = secrets.token_urlsafe(16)

            cur.execute("""
                UPDATE users
                SET share_token = ?
                WHERE id = ?
            """, (token, user[0]))

        # 3. Tabelul wishlist-urilor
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

        # 4. Tabelul produselor
        cur.execute("""
            CREATE TABLE IF NOT EXISTS wishlist_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                image_url TEXT NOT NULL,
                product_url TEXT NOT NULL,

                FOREIGN KEY (user_id)
                    REFERENCES users(id)
            )
        """)

        # 5. Migrare completă pentru produsele existente
        product_columns = [
            row[1]
            for row in cur.execute(
                "PRAGMA table_info(wishlist_items)"
            ).fetchall()
        ]

        if "wishlist_id" not in product_columns:
            cur.execute("""
                ALTER TABLE wishlist_items
                ADD COLUMN wishlist_id INTEGER
            """)

        if "price" not in product_columns:
            cur.execute("""
                ALTER TABLE wishlist_items
                ADD COLUMN price TEXT DEFAULT ''
            """)

        if "description" not in product_columns:
            cur.execute("""
                ALTER TABLE wishlist_items
                ADD COLUMN description TEXT DEFAULT ''
            """)

        # 6. Creăm wishlist implicit pentru fiecare utilizator
        users = cur.execute(
            "SELECT id FROM users"
        ).fetchall()

        for user in users:
            user_id = user[0]

            existing_wishlist = cur.execute("""
                SELECT id
                FROM wishlists
                WHERE user_id = ?
                ORDER BY id
                LIMIT 1
            """, (user_id,)).fetchone()

            if existing_wishlist:
                wishlist_id = existing_wishlist[0]
            else:
                cur.execute("""
                    INSERT INTO wishlists (user_id, name)
                    VALUES (?, ?)
                """, (user_id, "Wishlist-ul meu"))

                wishlist_id = cur.lastrowid

            # Asociem produsele vechi cu wishlist-ul implicit
            cur.execute("""
                UPDATE wishlist_items
                SET wishlist_id = ?
                WHERE user_id = ?
                  AND wishlist_id IS NULL
            """, (wishlist_id, user_id))

        # 7. Interacțiunile cu produsele
        cur.execute("""
            CREATE TABLE IF NOT EXISTS wishlist_interactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,

                status TEXT NOT NULL CHECK (
                    status IN ('planned', 'bought')
                ),

                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

                UNIQUE(product_id, user_id),

                FOREIGN KEY (product_id)
                    REFERENCES wishlist_items(id) ON DELETE CASCADE,

                FOREIGN KEY (user_id)
                    REFERENCES users(id) ON DELETE CASCADE
            )
        """)

        # Păstrăm maximum un cumpărător pentru fiecare produs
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
            CREATE UNIQUE INDEX IF NOT EXISTS
                idx_one_buyer_per_product
            ON wishlist_interactions(product_id)
            WHERE status = 'bought'
        """)

        con.commit()
        print("Baza de date a fost actualizată cu succes!")
        print("Baza de date utilizată:", DB_PATH)

    except Exception as error:
        con.rollback()
        print("Eroare la actualizarea bazei de date:", repr(error))
        raise

    finally:
        con.close()


if __name__ == "__main__":
    create_tables()
