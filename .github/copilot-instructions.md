## Purpose
This file gives succinct, repo-specific guidance for AI coding agents working on the NOVYA Physics API project.

## Big picture
- **Service:** HTTP API implemented in [main.py](main.py#L1). It wires together a RAG engine and an LLM service and exposes endpoints like `/ask`, `/quiz`, `/search`, `/list-pdfs`.
- **RAG engine:** [rag_engine.py](rag_engine.py#L1) extracts PDF text, chunks it (controlled by `CHUNK_SIZE` / `CHUNK_OVERLAP` in [config.py](config.py#L1)), creates/loads a FAISS index at `VECTOR_STORE_PATH`. Key methods: `initialize()`, `search_physics_content()`, `get_context_for_query()`.
- **LLM services:** Two implementations exist: local, rule-based tutor in [local_llm_service.py](local_llm_service.py#L1) and transformer-backed in [llm_service.py](llm_service.py#L1). Both expose `initialize()`, `generate_explanation(question, context)`, and `generate_quiz(topic, difficulty)`.
- **Config-driven:** [config.py](config.py#L1) is the single place for toggles: `USE_GEMINI`, `LOCAL_MODEL_NAME`, `EMBEDDING_MODEL`, `PHYSICS_DATA_PATH`, `VECTOR_STORE_PATH`, and server host/port. Agents should prefer changing config values over editing startup wiring.

## Developer workflows & commands
- Install deps: `pip install -r requirements.txt` (see [requirements.txt](requirements.txt#L1)).
- Run locally (simple): `python main.py` — the module starts uvicorn with config host/port (recommended for quick runs).
- Run with UVicorn (dev reload): `uvicorn main:app --reload --host 0.0.0.0 --port 8000`.
- Run quick API smoke tests: `python test_api.py` (expects server on localhost:8000).
- Build or re-create FAISS index: ensure PDFs in `./data/physics_pdfs`, then run `python test_pdfs.py` or start the server — `rag_engine` will create the index when missing. The index files are `./data/faiss_index.index` and `./data/faiss_index_meta.json` (derived from `VECTOR_STORE_PATH`).

## Project-specific conventions & patterns
- Startup lifecycle: `main.py` uses an async lifespan context to call `rag_engine.initialize()` and `llm_service.initialize()` before serving requests — prefer this lifecycle for deterministic startup.
- Model selection: `config.USE_GEMINI` toggles external API vs local model. Code falls back to local if Gemini initialization fails.
- RAG chunking: `rag_engine._chunk_pdf_texts()` uses section-splitting then length-based splitting. Respect `CHUNK_SIZE` and `CHUNK_OVERLAP` when modifying extraction logic.
- Prompting: `llm_service.generate_explanation()` assembles prompts with an explicit pattern (context block, instructions, constraints). When editing prompt behavior, preserve the instruction lines and the short-answer constraints.
- Quiz format: `llm_service.generate_quiz()` expects an exact format (QUESTION / OPTIONS / ANSWER / EXPLANATION). Tests and front-end rely on that structure.
- Error/response shape: LLM and RAG methods return dictionaries with `success` flags and fields like `explanation`, `quiz`, `model`, `error`. Keep shapes stable to avoid breaking `test_api.py`.

## Integration & external dependencies
- Embeddings: `sentence-transformers` (model from `config.EMBEDDING_MODEL`).
- Vector DB: FAISS CPU (`faiss-cpu`), index stored at `VECTOR_STORE_PATH` (.index + _meta.json).
- PDF extraction: `pypdf` used in `rag_engine._extract_pdf_text()`.
- Transformer models: `transformers` is used in `llm_service.py` (local model) and may be heavy on CPU/memory. The repo provides a simple fallback path in `llm_service._initialize_fallback()`.

## Files to inspect for changes
- API & wiring: [main.py](main.py#L1)
- RAG logic: [rag_engine.py](rag_engine.py#L1)
- Local LLM (rule + knowledge base): [local_llm_service.py](local_llm_service.py#L1)
- Transformer LLM: [llm_service.py](llm_service.py#L1)
- Config: [config.py](config.py#L1)
- Tests / utilities: [test_api.py](test_api.py#L1), [test_pdfs.py](test_pdfs.py#L1)

## Quick guidance for code edits by AI agents
- Prefer small, focused changes. Update `config.py` toggles instead of inlining values across files.
- When changing RAG chunking or embedding model, update `VECTOR_STORE_PATH` handling and provide a migration path (rebuild index). Mention index rebuild in PR description.
- Avoid loading very large models by default. If adding a new model, gate it behind `config` and provide fallbacks/tests.
- Keep endpoint contract stable: `/ask` returns a JSON with `explanation`, `question`, `model`, and `success`.

## Questions for maintainers (if unclear)
- Which local model names are intended to be supported by default for CI/dev? (see `LOCAL_MODEL_NAME` in [config.py](config.py#L1)).
- Any constraints on CPU vs GPU targets when adding transformer-backed features?

---
If anything here is missing or unclear, tell me which area you want expanded (startup, RAG indexing, LLM prompts, or tests) and I'll iterate.
