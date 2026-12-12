from .config import CHUNK_SIZE, CHUNK_OVERLAP


def chunk_text(text, size=CHUNK_SIZE, overlap=CHUNK_OVERLAP):
    """문단 단위로 모으되 size를 넘으면 자르고, 다음 청크에 overlap만큼 겹친다."""
    paras = [p.strip() for p in text.split("\n") if p.strip()]
    chunks, buf = [], ""
    for p in paras:
        while len(p) > size:  # 긴 문단은 강제 분할
            if buf:
                chunks.append(buf)
                buf = ""
            chunks.append(p[:size])
            p = p[size - overlap:]
        if len(buf) + len(p) + 1 > size and buf:
            chunks.append(buf)
            buf = buf[-overlap:] + "\n" + p
        else:
            buf = f"{buf}\n{p}" if buf else p
    if buf:
        chunks.append(buf)
    return chunks
