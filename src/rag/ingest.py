from . import db
from .chunk import chunk_text
from .config import RAW_DIR
from .embed import embed


def main():
    conn = db.connect()
    db.init(conn, reset=True)
    for path in sorted(RAW_DIR.glob("*.txt")):
        text = path.read_text(encoding="utf-8")
        title = text.split("\n", 1)[0]
        chunks = chunk_text(text)
        db.add_document(conn, title, f"https://www.korea.kr/briefing/policyBriefingView.do?newsId={path.stem}", chunks, embed(chunks))
        print(f"{title[:40]} -> {len(chunks)} chunks")
    n_d, n_c, n_v = (conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in ("documents", "chunks", "vec_chunks"))
    print(f"documents={n_d} chunks={n_c} vec_chunks={n_v}")


if __name__ == "__main__":
    main()
