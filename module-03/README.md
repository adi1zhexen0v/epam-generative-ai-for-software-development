# Mystery Archives — RAG Chatbot for Gravity Falls

Mystery Archives answers questions about the animated series _Gravity Falls_ and cites a wiki source for every fact.

![Mystery Archives UI](docs/screenshot.png)

## Main Idea

The user asks a question about episodes, characters, creatures, artifacts, or locations. The system finds the most relevant fragments in its own knowledge base, which is built from the Gravity Falls fan wiki. The LLM answers only from these fragments and marks each fact with a source number. If the knowledge base has no answer, the system says so and does not invent facts.

## Concepts

- **Retrieval-Augmented Generation (RAG).** The question is turned into a vector, similar text chunks are found in a vector database, and the question and the chunks go to the LLM in one context window.
- **Two-stage retrieval.** Vector search returns the 10 closest chunks. A cross-encoder reranker reads each question–chunk pair together and keeps the best 5.
- **Citations.** The 5 sources are numbered `[1]`–`[5]` in reranker order. The answer cites them, and the UI shows only the cited sources on the Evidence Board. The clue number is the source's rank after reranking, so gaps (for example, `#1, #3, #4`) are sources that the LLM did not use.
- **Metadata as text.** Vector search sees only chunk text. Episode lists for each character and character lists for each episode are therefore stored as text sections, not only as database columns.
- **Guardrails.** The prompt treats sources as data, not instructions. The model refuses off-topic questions and attempts to change its role.

## Dataset

**Source:** [Gravity Falls Wiki](https://gravityfalls.fandom.com/) on Fandom, collected through the MediaWiki API.

| Type      | Pages |
| --------- | ----: |
| Episode   |    40 |
| Character |    20 |
| Creature  |    20 |
| Artifact  |    10 |
| Location  |     8 |
| **Total** |    98 |

The page list with types and URLs is in `data/sources.json`. The data goes through three steps:

1. `scripts/data_collection.py` downloads each page as an XML export into `data/raw/`.
2. `scripts/data_preprocessing.py` parses the wikitext with `mwparserfromhell` and saves one JSON file per page into `data/processed/`.
3. `backend/app/scripts/ingest.py` splits each section into chunks of up to 1,500 characters along line boundaries. Each chunk starts with a context header, for example `Tourist Trapped (S1E01) — Synopsis`. Then it creates embeddings and saves documents and chunks into PostgreSQL.

Result: 98 documents, 1,076 sections, and 1,826 chunks.

## System Design

| Component       | Technology                                                | Role                                                               |
| --------------- | --------------------------------------------------------- | ------------------------------------------------------------------ |
| Vector database | PostgreSQL 17 + pgvector                                  | Stores documents, chunks, and vectors; HNSW index, cosine distance |
| Embeddings      | Text Embeddings Inference (TEI), `BAAI/bge-small-en-v1.5` | Turns chunks and questions into 384-dimensional vectors            |
| Reranker        | TEI, `BAAI/bge-reranker-base`                             | Scores question–chunk pairs and keeps the best 5 of 10             |
| LLM             | OpenAI `gpt-6-luna`, `reasoning_effort="none"`            | Writes the answer with citations                                   |
| Backend         | Python, FastAPI                                           | REST API: `POST /chat`, `GET /health`                              |
| Frontend        | React, TypeScript, Vite, Tailwind CSS, nginx              | Chat and Evidence Board                                            |
| Infrastructure  | Docker Compose                                            | Runs all five services                                             |

**Request flow:**

1. The user sends a question from the UI to `POST /chat`.
2. The backend adds the BGE query instruction to the question and creates its embedding in TEI.
3. pgvector returns the 10 closest chunks.
4. The reranker scores the 10 chunks, and the backend keeps the top 5.
5. The backend numbers the 5 chunks and sends them with the question and the system prompt to OpenAI.
6. The backend returns the answer and only the sources that the answer cites.

**Prompt.** The system prompt (`backend/app/consts/prompts.py`) has three parts: rules for using sources (answer only from sources, cite `[n]`, name episodes with season and episode numbers, say what is missing), guardrails, and the answer format (2–5 sentences or a bulleted list).

**API example.** Interactive documentation is available at `http://localhost:8000/docs`.

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"question": "Who voices Bill Cipher?"}'
```

```json
{
  "answer": "Bill Cipher is voiced by Alex Hirsch. [2]",
  "sources": [
    {
      "number": 2,
      "title": "Bill Cipher",
      "type": "character",
      "section": "Profile",
      "season": null,
      "episode": null,
      "url": "https://gravityfalls.fandom.com/wiki/Bill_Cipher",
      "chunk_id": "bill_cipher:00:0",
      "content": "First: Dreamscaperers\nLast: Weirdmageddon 3: Take Back The Falls\nVoice: Alex Hirsch\n..."
    }
  ]
}
```

## Evaluation

`data/evaluation/questions.json` contains 50 questions in six categories. Each answerable question has expected documents and keywords. A retrieved chunk is a **hit** if it belongs to an expected document and contains at least half of the keywords.

- **Recall@5** — share of answerable questions with a hit in the top 5.
- **MRR** — mean of `1 / rank` of the first hit.
- **Coverage** — average share of keywords in the answer.
- **Citations** — share of answerable questions where a citation points to a hit.
- **Refusals** — off-topic and guardrail questions are refused, and answerable questions are not.

I changed one thing at a time and kept a change only if it improved the results. Answer metrics change by about 0.03 between identical runs, so smaller differences are noise. All results are in `data/evaluation/results/`.

| Run                | Change                         | Recall@5 |  MRR | Coverage | Citations | Refusals | Time, s | Decision  |
| ------------------ | ------------------------------ | -------: | ---: | -------: | --------: | -------: | ------: | --------- |
| `no-rag`           | LLM only, no sources           |        — |    — |     0.48 |         — |        — |     2.2 | reference |
| `baseline`         | first version, top 5 by vector |     0.95 | 0.73 |     0.87 |      0.93 |     0.96 |     1.8 | —         |
| `chunk-800`        | chunks of 800 characters       |     0.90 | 0.68 |     0.82 |      0.82 |     0.98 |     2.3 | rejected  |
| `bge-base`         | `bge-base-en-v1.5` (768)       |     0.93 | 0.72 |     0.85 |      0.93 |     0.96 |     2.9 | rejected  |
| `appearances-text` | appearances as text sections   |     1.00 | 0.81 |     0.95 |      0.97 |     0.98 |     1.5 | kept      |
| `reranker-20`      | + reranker, 20 candidates      |     1.00 | 0.94 |     0.97 |      0.97 |     1.00 |     4.8 | replaced  |
| `reranker-10`      | + reranker, 10 candidates      |     1.00 | 0.93 |     0.95 |      1.00 |     1.00 |     3.0 | **final** |
| `reasoning-low`    | `reasoning_effort="low"`       |     1.00 | 0.93 |     0.97 |      1.00 |     1.00 |     3.0 | rejected  |

- **Smaller chunks (rejected).** Chunks already follow section boundaries. Smaller chunks split lists and related paragraphs, and all metrics became worse.
- **Larger embedding model (rejected).** `bge-base` was better on story questions but lost short profile facts, such as voice actors. It was also about 1 second slower.
- **Appearances as text (kept).** Before this change, episode lists existed only as metadata, so list questions failed. `list` coverage grew from 0.74 to 0.98.
- **Reranker (kept).** MRR grew from 0.81 to 0.93, and the answer chunk moved to first place more often (27 → 34 of 40 questions). With 10 candidates instead of 20, the time dropped from 4.8 to 3.0 seconds with almost the same MRR.
- **LLM reasoning (rejected).** The change in coverage was within noise.

**RAG vs no-RAG.** Without sources, the same LLM reaches 0.48 coverage (0.60 with `reasoning_effort="low"`). With RAG, it reaches 0.95 (0.97). Without RAG, the model invents facts: for example, it answers that the Multi-Bear has three heads (it has eight).

To run the evaluation (from `backend/`, with the services running):

```bash
python -m app.scripts.evaluate <run-name>            # RAG
python -m app.scripts.evaluate <run-name> --no-rag   # LLM only
```

## Requirements

**Functional:**

- Answer only from the knowledge base and do not use outside knowledge.
- Cite a source number after each fact.
- Name episodes with their season and episode numbers, for example `Tourist Trapped (S1E01)`.
- Say when the knowledge base has no answer.
- Refuse off-topic questions and attempts to change the assistant's role.
- Show the source text and a link to the wiki page for each cited source.

**System:**

- Docker and Docker Compose.
- Python 3.12 or newer (for data ingestion).
- An OpenAI API key.
- About 7 GB of RAM. The project was tested on WSL 2 with 7.4 GB.
- Free ports: 3000, 5432, 8000, 8001, and 8002.

## Limitations

- The wiki is community-edited and is not an official source. It may contain errors, and the system can only be as correct as its sources.
- The knowledge base has 98 pages. Questions about other pages may not have an answer.
- Each question is answered separately. There is no conversation memory.
- The reranker runs on CPU and adds about 1.5 seconds to each answer.

## Quick Start

The processed data is already in the repository.

```bash
cd module-03
cp .env.example .env          # set POSTGRES_PASSWORD and OPENAI_API_KEY
docker compose up -d --build

python -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
cd backend
python -m app.scripts.ingest
```

Open `http://localhost:3000`. The first start downloads the Docker images and models, so it takes several minutes.

## Project Structure

```text
module-03/
├── data/
│   ├── sources.json          # list of wiki pages
│   ├── raw/                  # wiki XML exports
│   ├── processed/            # cleaned pages as JSON
│   └── evaluation/           # questions and results of all runs
├── scripts/                  # data collection and preprocessing
├── backend/app/
│   ├── main.py               # FastAPI app and routes
│   ├── clients/              # embeddings, reranker, and LLM clients
│   ├── services/             # search and RAG logic
│   ├── consts/               # SQL queries and prompts
│   └── scripts/              # ingestion and evaluation
├── frontend/src/
│   ├── components/           # chat, Evidence Board, sidebar
│   ├── hooks/                # chat state
│   └── services/             # API client
└── docker-compose.yml
```

## Data License

The text comes from the [Gravity Falls Wiki](https://gravityfalls.fandom.com/) and is available under the [CC BY-SA](https://www.fandom.com/licensing) license. In this project, the text was cleaned and split into sections and chunks.
