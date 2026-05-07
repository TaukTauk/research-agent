# CLAUDE.md

This file provides context for AI coding assistants (Claude Code, Cursor, etc.) working
on this project. Read this before making any changes.

---

## What This Project Does

A multi-agent research pipeline. The user provides a topic. Three agents collaborate:
1. **Planner** — breaks topic into research questions
2. **Researcher** — searches the web and summarizes findings per question
3. **Writer** — synthesizes all findings into a structured whitepaper (markdown)

This is a proof-of-concept, not production code. Prioritize clarity and working output
over robustness or performance.

---

## Stack

- **Python 3.11+**
- **LangGraph** — agent orchestration (nodes, edges, state)
- **langchain-google-genai** — Gemini LLM integration
- **tavily-python** — web search tool
- **python-dotenv** — environment variable loading

---

## Project Structure

```
WhitePaperAgents/
├── main.py             # Entry point. Reads --topic arg or prompts user.
├── graph.py            # LangGraph StateGraph definition. Wires all agents.
├── agents/
│   ├── planner.py      # Takes topic → returns list of research questions
│   ├── researcher.py   # Takes one question → returns findings + sources
│   └── writer.py       # Takes all findings → returns whitepaper markdown
├── tools/
│   └── search.py       # Tavily search wrapper function
├── prompts/
│   ├── planner.txt     # System prompt for Planner agent
│   ├── researcher.txt  # System prompt for Researcher agent
│   └── writer.txt      # System prompt for Writer agent
├── output/             # All generated whitepapers saved here as .md files
├── .env                # API keys — never commit this file
└── requirements.txt
```

---

## LangGraph State Shape

The shared state object passed between nodes:

```python
class ResearchState(TypedDict):
    topic: str                          # Original user input
    questions: list[str]                # Output from Planner
    research_results: list[dict]        # Output from Researcher
                                        # Each: { question, findings, sources }
    whitepaper: str                     # Output from Writer (final markdown)
```

---

## Agent Responsibilities

### planner.py
- Receives: `state["topic"]`
- Calls Gemini with planner system prompt
- Returns: `{ "questions": [...] }` — list of 4–5 research question strings
- No tool calls

### researcher.py
- Receives: `state["questions"]`
- Loops over each question:
  - Calls `tools/search.py` with question as query
  - Calls Gemini with researcher system prompt + search results
  - Gemini returns structured summary: `{ question, findings, sources }`
- Returns: `{ "research_results": [...] }`

### writer.py
- Receives: `state["research_results"]`
- Calls Gemini with writer system prompt + all findings
- Gemini returns full whitepaper in markdown
- Returns: `{ "whitepaper": "..." }`
- Also saves output to `output/whitepaper_<slug>_<timestamp>.md`

---

## graph.py Pattern

```python
from langgraph.graph import StateGraph, END

graph = StateGraph(ResearchState)
graph.add_node("planner", planner_node)
graph.add_node("researcher", researcher_node)
graph.add_node("writer", writer_node)

graph.set_entry_point("planner")
graph.add_edge("planner", "researcher")
graph.add_edge("researcher", "writer")
graph.add_edge("writer", END)

app = graph.compile()
```

---

## Prompting Guidelines

- System prompts live in `prompts/` as `.txt` files — load them at runtime
- Keep prompts focused on one agent's job only
- Planner prompt: emphasize diverse, non-overlapping questions
- Researcher prompt: emphasize concise factual bullets + always extract source URLs
- Writer prompt: emphasize academic tone, structured sections, proper flow

---

## Environment Variables

```
GOOGLE_API_KEY=    # Required — Gemini API access (get from aistudio.google.com)
TAVILY_API_KEY=    # Required — Tavily web search
```

Load with:
```python
from dotenv import load_dotenv
load_dotenv()
```

---

## Running the Project

```bash
# Install dependencies
pip install -r requirements.txt

# Run with topic argument
python main.py --topic "Impact of AI in Healthcare"

# Run interactively (will prompt for topic)
python main.py
```

---

## Output Format

Whitepapers are saved to `output/` as:
```
output/whitepaper_impact-of-ai-in-healthcare_20260507_143022.md
```

Expected whitepaper structure:
```markdown
# [Topic Title]

## Abstract
...

## Introduction
...

## [Section per research question]
...

## Conclusion
...

## References
- [Source title](url)
- ...
```

---

## Key Constraints

- **Do not** add a database or persistent storage — keep it stateless
- **Do not** add authentication — CLI only for now
- **Do not** add a frontend yet — that's a stretch goal
- **Keep each agent file focused** — one agent per file, no shared logic in agent files
- **Model to use:** `gemini-2.5-flash` — hardcoded as `MODEL` constant in each agent file
- This is a 2-day PoC — prefer working and readable over clever and optimized

---

## Common Issues

| Issue | Fix |
|-------|-----|
| Tavily returns no results | Try broader search query; check TAVILY_API_KEY |
| Gemini response not structured | Tighten system prompt; ask for JSON output explicitly |
| Gemini model not found (404) | Update MODEL constant in agent files to a current model name |
| LangGraph state not updating | Make sure node returns a dict matching state keys |
| Output file not saved | Check `output/` directory exists; writer.py handles creation |

---

## Stretch Goals (do not implement unless core is working)

- Stream Writer output to console with `stream_mode="values"`
- FastAPI endpoint `POST /research` that returns SSE stream
- Parallel researcher execution using `asyncio.gather`
- PDF export from markdown
