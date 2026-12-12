import sqlite3
import sqlite_vec
from .config import DB_PATH, EMBED_DIM


def connect(path=DB_PATH):
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.enable_load_extension(True)
    sqlite_vec.load(conn)
    conn.enable_load_extension(False)
    return conn


def init(conn, reset=False):
    if reset:
        conn.executescript("DROP TABLE IF EXISTS vec_chunks; DROP TABLE IF EXISTS chunks; DROP TABLE IF EXISTS documents;")
    conn.executescript(f"""
    CREATE TABLE IF NOT EXISTS documents(id INTEGER PRIMARY KEY, title TEXT, source TEXT);
    CREATE TABLE IF NOT EXISTS chunks(id INTEGER PRIMARY KEY, doc_id INTEGER REFERENCES documents(id), idx INTEGER, text TEXT);
    CREATE VIRTUAL TABLE IF NOT EXISTS vec_chunks USING vec0(embedding float[{EMBED_DIM}] distance_metric=cosine);
    """)


def add_document(conn, title, source, chunks, vectors):
    doc_id = conn.execute("INSERT INTO documents(title, source) VALUES (?,?)", (title, source)).lastrowid
    for i, (text, vec) in enumerate(zip(chunks, vectors)):
        cid = conn.execute("INSERT INTO chunks(doc_id, idx, text) VALUES (?,?,?)", (doc_id, i, text)).lastrowid
        conn.execute("INSERT INTO vec_chunks(rowid, embedding) VALUES (?,?)", (cid, sqlite_vec.serialize_float32(vec)))
    conn.commit()
    return doc_id


def search(conn, qvec, k):
    return conn.execute("""
        SELECT c.id, d.title, d.source, c.idx, c.text, v.distance
        FROM vec_chunks v JOIN chunks c ON c.id = v.rowid JOIN documents d ON d.id = c.doc_id
        WHERE v.embedding MATCH ? AND k = ? ORDER BY v.distance
    """, (sqlite_vec.serialize_float32(qvec), k)).fetchall()
