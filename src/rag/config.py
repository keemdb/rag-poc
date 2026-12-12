from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / "data" / "raw"
DB_PATH = ROOT / "data" / "rag.db"

EMBED_MODEL = "intfloat/multilingual-e5-small"  # 약 470MB, 한국어 지원, 512토큰
EMBED_DIM = 384
CHUNK_SIZE = 500
CHUNK_OVERLAP = 80
TOP_K = 4
LLM_MODEL = "claude-sonnet-5-5"
# 최상위 청크 cosine 거리가 이 값보다 크면 LLM 호출 없이 "자료 없음" 처리. None이면 비활성.
# e5-small은 거리가 좁게 몰려(정답 최대 0.149 vs 답변불가 최소 0.159) 안전한 임계값이 없어 꺼 둠.
MAX_DISTANCE = None
