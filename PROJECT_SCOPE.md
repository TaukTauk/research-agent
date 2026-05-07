# Research Agent — Project Scope

## Overview

A multi-agent AI pipeline that accepts a research topic from the user, autonomously plans,
researches, and produces a structured whitepaper in markdown format. Built as a working
proof of concept in 2 days. Not production-ready — focus is on demonstrating agent
orchestration and output quality.

---

## Goals

- Demonstrate a working multi-agent pipeline (Planner → Researcher → Writer)
- Produce a readable, structured whitepaper from a single topic input
- Run locally on a host machine first, then migrate to a VMware VM
- Keep the codebase simple enough to understand, extend, and demo

---

## Out of Scope

- Authentication or user management
- Persistent storage / database
- Frontend UI (CLI only for now)
- Production error handling and retries
- Parallel research execution (sequential is fine for PoC)
- PDF export (markdown output only)

---

## Tech Stack

| Layer         | Tool                        |
|---------------|-----------------------------|
| Language      | Python 3.11+                |
| Agent framework | LangGraph                 |
| LLM           | Claude via Anthropic API    |
| Web search    | Tavily API                  |
| Config        | python-dotenv (.env file)   |
| Output        | Markdown file               |

---

## Agents

### 1. Planner Agent
- **Input:** raw topic string from user
- **Task:** decompose topic into 4–5 focused research questions
- **Output:** list of research questions (structured)
- **LLM call:** yes (Claude)

### 2. Researcher Agent
- **Input:** one research question at a time
- **Task:** run Tavily web search → Claude summarizes findings into key points
- **Output:** `{ question, findings, sources[] }` per question
- **LLM call:** yes (Claude, one call per question)
- **Tool call:** yes (Tavily, one call per question)

### 3. Writer Agent
- **Input:** all `{ question, findings, sources[] }` pairs
- **Task:** synthesize into a structured whitepaper
- **Output:** markdown document saved to `output/`
- **LLM call:** yes (Claude, single call with all context)

---

## Project Structure

```
research-agent/
├── .env                    # API keys (never commit)
├── .env.example
├── CLAUDE.md               # Project context for AI assistants
├── README.md
├── main.py                 # Entry point — CLI topic input
├── graph.py                # LangGraph graph definition
├── agents/
│   ├── __init__.py
│   ├── planner.py          # Planner agent logic
│   ├── researcher.py       # Researcher agent logic
│   └── writer.py           # Writer agent logic
├── tools/
│   ├── __init__.py
│   └── search.py           # Tavily search wrapper
├── prompts/
│   ├── planner.txt         # System prompt for planner
│   ├── researcher.txt      # System prompt for researcher
│   └── writer.txt          # System prompt for writer
├── output/                 # Generated whitepapers saved here
│   └── .gitkeep
└── requirements.txt
```

---

## User Flow

```
User runs:
  python main.py --topic "Impact of AI in Healthcare"
  OR
  python main.py   (then prompted to enter topic)
        │
        ▼
[PLANNER AGENT]
  Claude decomposes topic into 4–5 research questions
        │
        ▼
[RESEARCHER AGENT]  — loops per question
  For each question:
    1. Tavily search (top 5 results)
    2. Claude summarizes into key findings + extracts sources
        │
        ▼
[WRITER AGENT]
  Claude synthesizes all findings into whitepaper:
    - Abstract
    - Introduction
    - Section per research question
    - Conclusion
    - References
        │
        ▼
[OUTPUT]
  output/whitepaper_<slug>_<timestamp>.md
  Console: "Whitepaper saved to output/whitepaper_..."
```

---

## Stretch Goals (if time allows)
- Stream Writer output to console as it generates
- Simple web UI with FastAPI + Server-Sent Events
- Parallel research (run all questions concurrently)
- Export to PDF via `markdown-pdf` or `weasyprint`

---

## Environment Variables

```
ANTHROPIC_API_KEY=
TAVILY_API_KEY=
```

---

## Success Criteria

Given topic `"Impact of AI in Healthcare"`:
- Planner produces 4–5 coherent research questions
- Researcher returns findings with at least 1 source per question
- Writer produces a readable whitepaper of 800–2000 words
- Output file saved correctly in `output/`
- Full run completes in under 3 minutes
