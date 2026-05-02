# ☢️ Doomsday AI

> *An offline, privacy-first survival assistant. Because when the internet goes down, you still need answers.*

No cloud. No API calls. No data leaving your machine. Just a locally running LLM grounded in a curated survival knowledge base — ready when everything else isn't.

---

## What is this?

Doomsday AI is a fully offline RAG (Retrieval Augmented Generation) pipeline built on top of Llama 3.2 3B. It combines:

- **Curated survival PDFs** — NDMA guidelines, WHO emergency response, radiation response manuals
- **Filtered Wikipedia** — ~1700 disaster/survival relevant articles extracted from Simple English Wikipedia
- **FAISS vector index** — fast semantic search over 20,000+ chunks, no internet required
- **Llama 3.2 3B via Ollama** — runs entirely on your hardware

Ask it what to do during an earthquake. Ask it about radiation protocols. Ask it about the Bhopal gas tragedy. It will answer from its own knowledge base, cite its sources, and never phone home.

---

## Why not just use ChatGPT?

Every message you send to ChatGPT goes to OpenAI's servers. They store it. Their privacy policy allows commercial use of your data.

Doomsday AI runs on your machine. Your queries are physically impossible for anyone to access — including me, the person who built this.

Also, ChatGPT doesn't work when the power grid goes down. Doomsday AI does.

---

## Architecture

```
User Query
    ↓
Query Expansion (Llama rewrites query for better retrieval)
    ↓
Embedding Model (all-MiniLM-L6-v2) → Query Vector
    ↓
FAISS Similarity Search → Top 5 Relevant Chunks
    ↓
Chunks + Query → Prompt → Llama 3.2 3B (via Ollama)
    ↓
Grounded Answer + Source Citations
```

**Two knowledge sources merged into one FAISS index:**
- `pdfs/` → NDMA, WHO, Radiation Response, Cyclone SOP (India-focused)
- `wiki/` → Filtered Simple English Wikipedia (disaster/survival articles only)

---

## Stack

| Component | Tool |
|---|---|
| LLM | Llama 3.2 3B via Ollama |
| Embeddings | all-MiniLM-L6-v2 (HuggingFace) |
| Vector Store | FAISS (CPU/GPU) |
| Orchestration | LangChain LCEL |
| PDF Parsing | PyPDFLoader |
| Wiki Parsing | Custom parser (bz2 stream) |
| Query Expansion | Few-shot prompting with Llama |

---

## Project Structure

```
doomsday/
├── pdfs/                  ← survival PDFs go here
├── wiki/
│   └── filtered_articles.json
├── index/
│   ├── faiss_index.faiss
│   └── faiss_index.pkl
└── src/
    ├── ingest.py          ← load + chunk + embed PDFs
    ├── wiki_parse.py      ← filter + clean Wikipedia dump
    ├── wiki_ingest.py     ← embed + merge Wikipedia into FAISS
    └── query.py           ← the actual chatbot
```

---

## Setup

### Prerequisites
- Python 3.10+
- [Ollama](https://ollama.com) installed
- NVIDIA GPU recommended (CUDA 11.8+), CPU works too

### 1. Clone and install dependencies

```bash
git clone https://github.com/yourusername/doomsday-ai
cd doomsday-ai
pip install langchain langchain-community langchain-ollama sentence-transformers faiss-cpu PyPDF2 torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
```

### 2. Pull the model

```bash
ollama pull llama3.2:3b
```

### 3. Add your survival PDFs

Drop your PDFs into the `pdfs/` folder. Recommended sources:
- [NDMA Guidelines](https://ndma.gov.in) — India's National Disaster Management Authority
- WHO Emergency Response Manuals
- CDC Radiation Emergency Guides

### 4. Download Simple English Wikipedia dump

```
https://dumps.wikimedia.org/simplewiki/latest/simplewiki-latest-pages-articles.xml.bz2
```

Place the `.bz2` file in the root `doomsday/` directory.

### 5. Build the knowledge base

```bash
# Step 1 - Process PDFs
cd src
python ingest.py

# Step 2 - Filter Wikipedia
python wiki_parse.py

# Step 3 - Merge Wikipedia into index
python wiki_ingest.py
```

### 6. Run

```bash
# Terminal 1 - keep this running
ollama serve

# Terminal 2
cd src
python query.py
```

---

## Example

```
You: what to do if a radiation breaks out?

[Query rewritten to: radiation disaster emergency preparedness plans]

Doomsday AI: Based on the provided context, here's a detailed step-by-step answer:

1. Identify the type of radiation emergency
2. Assess the level of hazard — containment breaches, wind speed, projected effects
3. Decide on evacuation or shelter-in-place
4. Identify safe zones or evacuation routes
5. Notify affected individuals and communities
6. Coordinate with response agencies
7. Monitor radiation levels continuously
8. Implement decontamination, PPE distribution, medical care

Sources: Radiation Response Briefing Manual (pdfs/radiation_response.pdf)

You: What caused the Bhopal gas tragedy?

Doomsday AI: The use of hazardous chemicals (MIC) instead of less dangerous ones,
and storing these chemicals in large tanks instead of over 200 steel drums.

Sources: Bhopal disaster (wikipedia)
```

---

## How RAG prevents hallucination

Llama 3.2 3B on its own will confidently give you wrong answers. Ask it which country borders both Afghanistan and China but not India — it'll say Pakistan. (Pakistan borders India. The answer is Tajikistan.)

RAG fixes this by injecting verified source text into every query. The model doesn't need to remember facts — it reads them from retrieved chunks in real time. The model becomes a language engine. The knowledge base becomes the brain.

---

## Roadmap

- [x] PDF ingestion pipeline
- [x] Wikipedia filtering + parsing
- [x] GPU accelerated embedding
- [x] Merged FAISS index
- [x] Query expansion
- [x] Source citations
- [ ] Android mobile app (Phase 2)
- [ ] llama.cpp integration for on-device inference
- [ ] Quantized GGUF model for mobile (Q4_0)
- [ ] Compressed FAISS index (IVFScalarQuantizer) for mobile RAM
- [ ] Flutter UI

---

## Why the name?

Because it's built for when things go wrong. Not just war zones — power outages, natural disasters, network blackouts, or just people who don't want a corporation reading their queries.

Privacy isn't a feature. It's the point.

---

## License

MIT — do whatever you want with it.

---

*Built by a 2nd year CS student at Integral University, Lucnknow. Powered by spite against cloud dependency.*
