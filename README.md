# RAG PoC

공공데이터(정책브리핑 보도자료) 10건을 청킹·임베딩해 SQLite에 저장하고, 질문과 관련된 청크만 근거로 Claude가 답하는 로컬 RAG PoC.

- Vector DB: SQLite + [sqlite-vec](https://github.com/asg017/sqlite-vec)
- 임베딩: `intfloat/multilingual-e5-small` (로컬, 384차원)
- 답변: Claude API (`anthropic` SDK)
- UI: Streamlit

## 준비

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt && .venv/bin/pip install -e .
echo 'ANTHROPIC_API_KEY=여기에_키' > .env   # .env는 git에 올라가지 않음
```

## 실행

```bash
.venv/bin/python -m rag.fetch     # 문서 10건 다운로드 -> data/raw/
.venv/bin/python -m rag.ingest    # 청킹 + 임베딩 + SQLite 저장 -> data/rag.db
.venv/bin/python -m rag.ask "질문"  # CLI 질의
.venv/bin/streamlit run app.py    # 웹 UI
.venv/bin/python eval/run_eval.py # 검색 평가 (LLM 호출 없음)
```

`data/`는 git에 포함되지 않으며 위 명령으로 재생성됩니다. 문서는 목록 페이지의 최신 글을 가져오므로 실행 시점에 따라 내용이 달라질 수 있고, 그러면 `eval/questions.json`의 문서 번호도 맞지 않습니다.
