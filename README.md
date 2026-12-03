# Nuit_l-info_2026

## Project structure

- `frontend/` contains the Vite and vanilla HTML/CSS/JavaScript application.
- `backend/` contains the Node.js server and Python backend packages.
- `backend/rag/documents/` contains the real and fictional museum knowledge.
- `backend/rag/chroma_db/` stores the local ChromaDB database and is ignored by Git.

## Python RAG

From the project root, install the backend dependency and run the existing scripts:

```powershell
python -m pip install -r backend/requirements.txt
python -m backend.rag.ingest
python -m backend.rag.retrieve
```

Ingestion updates the local ChromaDB database. The database is local runtime data and should not be committed.