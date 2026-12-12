from functools import lru_cache
import numpy as np
from .config import EMBED_MODEL


@lru_cache(maxsize=1)
def _model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(EMBED_MODEL)


def embed(texts, batch_size=16, kind="passage"):
    """문서/질문 공통 임베딩 (정규화된 float32 벡터). e5 모델은 "query: "/"passage: " 접두어가 필요하다."""
    texts = [f"{kind}: {t}" for t in texts]
    v = _model().encode(texts, batch_size=batch_size, normalize_embeddings=True, show_progress_bar=len(texts) > 16)
    return np.asarray(v, dtype=np.float32)
