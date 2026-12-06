"""Dump key tables from mouse-m3_datav1.db (read-only)."""
import sqlite3

db_path = r"C:\Users\Usuario\AppData\Local\ELG KAUS  Files\db\mouse-m3_datav1.db"
con = sqlite3.connect(f"file:///{db_path.replace(chr(92), '/')}?mode=ro", uri=True)
cur = con.cursor()
tables = [r[0] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table'")]
print("Tables:", tables)
for t in tables:
    if t.startswith("sqlite_"):
        continue
    rows = cur.execute(f"SELECT * FROM {t}").fetchall()
    cols = [d[0] for d in cur.description]
    print(f"\n=== {t} ({len(rows)} rows) ===")
    print("Cols:", cols)
    for r in rows[:20]:
        print(" ", r)
