# Project: Central I

## What This Is
A self-hosted, self-learning cognitive monitoring system designed for a single user. This is a private case study — software built by one person, for one person. It is NOT a product, NOT a wellness app, NOT generalizable.

The system tracks the full spectrum of the user's internal cognitive life — moods, thoughts, persona dynamics, desires, habits, logic patterns — and uses machine learning to learn, understand, and predict how these affect behavior, identity, and the central "I" over a lifetime.

It operates with the combined analytical depth of a psychiatrist, psychologist, philosopher, and neuroscientist — all running locally, all self-hosted, all private.

## The User's Cognitive Framework (GROUND TRUTH)

This framework comes from the user's own self-reflection. Treat it as the domain model — not a hypothesis to validate against external psychology.

### Persona Module Architecture
The user's identity is a system of **functional modules**, not competing sub-personalities:

- **Male Persona (Capability / Means / Infrastructure):** The "how." Physical capability, stability, independence, mechanical discipline. The execution layer.
- **Female Persona (Value / Ends / Direction):** The "why." Ideas, desires for travel, social connections, specific hobbies. The purpose layer.

### The Purpose Equation
`Purpose = Capability × Value`
Neither persona alone produces purpose. Male without Female = aimless infrastructure. Female without Male = unfulfilled desire. The system must track both independently AND model their interaction.

### The Central "I"
The emergent identity from integrating all modules. Not static — a dynamic equilibrium. The core ML objective is to model the state, stability, and trajectory of this central "I" over time.

### Purpose Vacuum
When a module containing high-value data (ideas, hobbies, connections) is suppressed, a purpose vacuum forms. The system must detect and flag these as critical state changes.

## Architecture

### Four Layers (all local)
1. **Data Ingestion** — Captures raw cognitive, behavioral, and contextual signals
2. **Processing Pipeline** — NLP, emotion extraction, persona classification, temporal tagging
3. **ML Core** — Fine-tuned LLM, custom classifiers, time-series models, anomaly detection
4. **Dashboard / Interface** — Admin panel for visual analysis

### Universal Event Schema
Every piece of data entering the system, regardless of source, conforms to one structure:
```json
{
  "source": "mobile_journal | watch_health | manual_entry | ...",
  "event_type": "thought | mood | biometric | habit | ...",
  "content": {},
  "metadata": { "persona_hint": null, "context": null, "location": null },
  "timestamp": "ISO8601",
  "confidence": 0.0
}
```
New input sources = new adapters that output this shape. The pipeline never cares where data came from.

### Data Domains
- Mood & Emotion — states, intensity, triggers, duration
- Thought Streams — content, themes, cognitive distortions
- Persona Dynamics — Male/Female activation, balance, conflicts
- Desires & Imagination — goals, fantasies, aspirations
- Habits & Behavior — routines, adherence, changes
- Logic & Reasoning — decision patterns, biases
- Central "I" State — identity coherence, persona integration
- External Impact — how internal states affect relationships, work, image

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Language | Python |
| Backend | FastAPI |
| DB (Structured) | PostgreSQL + TimescaleDB |
| DB (Vector) | ChromaDB or Qdrant (local) |
| DB (Graph) | Neo4j or NetworkX |
| ML | PyTorch + HuggingFace Transformers |
| LLM Runtime | Ollama or vLLM (local) |
| Frontend | React + Tailwind + Recharts/D3 |
| Task Queue | Celery + Redis |
| Containers | Docker Compose |
| Encryption | SQLCipher + LUKS + age |

## Input Sources (Current Plan)
- **Mobile PWA** — Journal, diary, thought bubbles, quick-tag input (primary input method)
- **Galaxy Watch 8** — Health metrics via Samsung Health SDK / Health Connect API (Phase 2 adapter)
- **Manual entry** — Structured forms for specific data types

## ML Philosophy
- **No pretrained bias.** Models fine-tuned on this user's data only. No population norms imposed.
- **Self-learning.** Continuous learning from new data + user corrections. No manual retraining cycles.
- **Multi-disciplinary lens.** Psychiatry (patterns), psychology (behavior), philosophy (identity), neuroscience (cognitive states).
- **Quality over scale.** Small, curated personal datasets > large generic datasets.
- **Case study, not product.** Every decision serves this one user.

## Development Phases
- **Phase 1 (Weeks 1-6):** Foundation — Docker, PostgreSQL, Redis, Ollama, FastAPI backend, encrypted storage, basic journaling input, React dashboard shell
- **Phase 2 (Weeks 7-12):** NLP Pipeline — Local LLM integration, emotion extraction, persona classification, thought tagging, dashboard wiring
- **Phase 3 (Weeks 13-20):** ML Core — Time-series models, anomaly detection, bio/mind-profile graph, Purpose Equation scoring, Central "I" modeling
- **Phase 4 (Weeks 21-28):** Agentic Layer — Query console, self-reflection prompts, data export, privacy audit

## Current Phase: Phase 1
**Immediate build order:**
1. Define universal event schema + build ingestion API (FastAPI)
2. Build minimal PWA input interface (text box + quick-tag buttons)
3. Build first processing worker (raw text → local LLM → emotion + persona markers → enriched event)

## Coding Conventions
- Python 3.11+
- Type hints everywhere
- Async FastAPI endpoints
- Pydantic models for all schemas
- Black formatter, ruff linter
- Tests with pytest
- Commits: conventional commits (feat:, fix:, docs:, etc.)
- No code leaves the local machine for processing user cognitive data

## Privacy Constraint
This is the #1 architectural constraint. Every design decision must satisfy:
- Zero external telemetry
- No cloud inference for user data
- Full-disk + application-level encryption
- All models run locally
- Single-user, local auth only
- Full data export + delete as first-class features

## Project Structure (Target)
```
central-i/
├── docker-compose.yml
├── CLAUDE.md
├── .env
├── .gitignore
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── api/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── core/
│   ├── tests/
│   └── requirements.txt
├── frontend/
│   ├── src/
│   └── package.json
├── ml/
│   ├── models/
│   ├── training/
│   └── inference/
├── ingestion/
│   └── adapters/
└── scripts/
```
