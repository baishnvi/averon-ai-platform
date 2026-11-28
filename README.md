# Averon — Private AI Platform Prototype

Runs on a laptop CPU. No paid APIs. One command to demo.

## Setup
```
make setup        # or: pip install -e ".[dev]"
```

## Run
```
make demo         # macOS/Linux
python -m scripts.demo   # any OS (incl. Windows)
```

## Test
```
make test         # or: python -m pytest
make lint
make typecheck
```

## Evaluation
```
python -m averon.eval.run
```

## Load test
```
make load-test
```

## Serve (API)
```
make serve   # http://localhost:8000  (set AVERON_API_KEY for auth)
```

## UI (optional, premium Gradio)
```
make ui   # launches local web UI
```

## Optional: real model (Phase 8)
Install Ollama and pull a <=8B model, then:
```
AVERON_GENERATOR_BACKEND=ollama AVERON_OLLAMA_MODEL=llama3.2:3b make demo
```
Default remains the stub so the zip runs offline.

## What is real
- Retrieval: BM25 + dense (hashing fallback) + RRF fusion, session-year and metadata filters.
- Numeric faithfulness guard with unit tests.
- Grounded Q&A with citations and refusal.
- Hirrx ranking with explanations.
- Fairness report (top-k selection rates vs pool) and maternity-gap neutrality.

## What is stubbed
- LLM generation (stub generator; no Ollama).
- Dense embeddings fall back to a hashing embedder if sentence-transformers is absent.
- No real OCR, auth, UI, or deployment.

## With two more weeks
- Cross-encoder re-ranker, Indic transliteration, real table extraction, DPDP erasure flow, load test.
##Live Demo
<img width="1366" height="768" alt="Screenshot (668)" src="https://github.com/user-attachments/assets/5827c017-6661-4ffc-b49e-8191e10fa3b9" />

<img width="1366" height="768" alt="Screenshot (669)" src="https://github.com/user-attachments/assets/8d1b5e58-2f73-416f-80f0-4cb073e21163" />

<img width="1366" height="768" alt="Screenshot (670)" src="https://github.com/user-attachments/assets/7fdf6d5b-c0af-4976-a3e7-d45fff60059a" />

<img width="1366" height="768" alt="Screenshot (671)" src="https://github.com/user-attachments/assets/e702ccbc-9b83-44b9-bc34-1efd7db511dd" />



