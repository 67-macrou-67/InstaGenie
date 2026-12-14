from database import connect, DB_PATH

con = connect()

cur = con.cursor()
cur.execute("PRAGMA table_info(wishlist_items)")

print("Baza de date:", DB_PATH)
print("Coloane existente:")

for column in cur.fetchall():
    print(column[1])

con.close()