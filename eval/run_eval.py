"""검색 평가: 정답 문서가 top-k에 들어오는지(hit@k), 첫 정답 순위(MRR), 정답 키워드가 청크에 있는지.
답변불가 질문은 최상위 거리(distance)만 출력. LLM 호출 없음 (--answer 주면 답변까지 확인)."""
import json
import sys
from pathlib import Path
from rag import db
from rag.config import MAX_DISTANCE, TOP_K
from rag.embed import embed

K = TOP_K
items = json.loads((Path(__file__).parent / "questions.json").read_text(encoding="utf-8"))
conn = db.connect()
n = hit = kw_hit = 0
max_pos = 0.0
rr = 0.0
neg = []
for it in items:
    hits = db.search(conn, embed([it["q"]], kind="query")[0], K)
    ids = [h[2].rsplit("=", 1)[-1] for h in hits]
    if it["doc"] is None:
        neg.append((it["q"], hits[0][5]))
        continue
    n += 1
    max_pos = max(max_pos, hits[0][5])
    ok = it["doc"] in ids
    rank = ids.index(it["doc"]) + 1 if ok else None
    kw = any(it["kw"] in h[4] for h in hits)
    hit += ok; kw_hit += kw; rr += 1 / rank if ok else 0
    print(f"{'OK ' if ok else 'MISS'} rank={rank} kw={'Y' if kw else 'N'}  {it['q']}")
print(f"\nhit@{K}={hit}/{n}  MRR={rr/n:.2f}  keyword-in-topk={kw_hit}/{n}")
print(f"\n정답 질문 최상위 distance 최대값={max_pos:.3f} (임계값 {MAX_DISTANCE})")
print("\n[답변불가 질문] 최상위 distance (정답 질문은 보통 0.25~0.45):")
for q, d in neg:
    print(f"  dist={d:.3f} -> {'차단' if MAX_DISTANCE is not None and d > MAX_DISTANCE else '통과(미차단)'}  {q}")
