Agentic AI Insights Generator
=============================

FastAPI service that analyzes a student's academic and extracurricular profile and suggests multi-direction career/talent pathways with actionable roadmaps. Uses a lightweight RAG over CSV datasets with FAISS + SentenceTransformers.

Quickstart
----------

1) Install Python 3.10+ and create a venv (recommended).

2) Install dependencies:

```bash
pip install -r requirements.txt
```

3) Run the API:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

4) Try endpoints (examples):

```bash
curl http://localhost:8000/student/CSE22001/profile
curl http://localhost:8000/student/CSE22001/employment-stats
curl http://localhost:8000/student/CSE22001/multi-path-suggestions
curl http://localhost:8000/student/CSE22001/roadmap
```

Notes
-----
- The vector index is built automatically on first query and cached in `vectors/`.
- Update CSVs in `data/` to add more students, employment stats, scholarships, and events.
- You can change the embedding model via `EMBEDDING_MODEL` env var.

