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
<img width="1600" height="989" alt="WhatsApp Image 2026-11-28 at 2 24 41 PM (1)" src="https://github.com/user-attachments/assets/9e18189b-e779-43a3-b5a8-1826ad3c6367" />

<img width="1600" height="979" alt="WhatsApp Image 2026-11-28 at 2 24 41 PM" src="https://github.com/user-attachments/assets/d41f627f-0044-4896-8b8b-073a0f642ca3" />

<img width="1600" height="984" alt="WhatsApp Image 2026-11-28 at 2 24 40 PM (1)" src="https://github.com/user-attachments/assets/abfad116-b9a3-46a7-9ef6-3b3c58fbbdb0" />

<img width="1600" height="994" alt="WhatsApp Image 2026-11-28 at 2 24 40 PM" src="https://github.com/user-attachments/assets/be511054-8edc-45e6-ad53-e12b43f8ee6a" />








