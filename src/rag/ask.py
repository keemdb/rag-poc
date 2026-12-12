import sys
import anthropic
from dotenv import load_dotenv
from . import db
from .config import LLM_MODEL, MAX_DISTANCE, ROOT, TOP_K
from .embed import embed

SYSTEM = (
    "당신은 제공된 [자료] 청크만을 근거로 답하는 어시스턴트입니다. "
    "자료에 근거가 없으면 '제공된 자료에서 확인할 수 없습니다'라고 답하세요. "
    "답변 끝에 근거로 사용한 청크 번호를 [1], [2] 형태로 인용하세요."
)


def retrieve(question, k=TOP_K):
    conn = db.connect()
    return db.search(conn, embed([question], kind="query")[0], k)


def answer(question, k=TOP_K):
    hits = retrieve(question, k)
    if not hits or (MAX_DISTANCE is not None and hits[0][5] > MAX_DISTANCE):
        return "제공된 자료에서 확인할 수 없습니다. (관련 청크를 찾지 못했습니다.)", hits
    context = "\n\n".join(f"[{i}] (출처: {h[1]})\n{h[4]}" for i, h in enumerate(hits, 1))
    client = anthropic.Anthropic()
    msg = client.messages.create(
        model=LLM_MODEL, max_tokens=1024, system=SYSTEM,
        messages=[{"role": "user", "content": f"[자료]\n{context}\n\n[질문]\n{question}"}],
    )
    text = "".join(b.text for b in msg.content if b.type == "text")
    return text, hits


def main():
    load_dotenv(ROOT / ".env")
    q = " ".join(sys.argv[1:]) or input("질문> ")
    text, hits = answer(q)
    print(text, "\n\n--- 근거 청크 ---")
    for i, h in enumerate(hits, 1):
        print(f"[{i}] dist={h[5]:.3f} {h[1]} (#{h[3]})\n    {h[4][:80].replace(chr(10), ' ')}...\n    {h[2]}")


if __name__ == "__main__":
    main()
