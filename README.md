# WhitePaperAgents

A multi-agent AI pipeline that takes a research topic and produces a structured whitepaper in markdown format. Built as a proof of concept using LangGraph, Google Gemini, and Tavily web search.

## How It Works

Three agents run in sequence:

```
Planner → Researcher (loops per question) → Writer → output/*.md
```

1. **Planner** — breaks your topic into 4–5 focused research questions
2. **Researcher** — searches the web and summarizes findings for each question
3. **Writer** — synthesizes all findings into a structured academic whitepaper

## Prerequisites

- Python 3.11+
- A [Google AI Studio](https://aistudio.google.com) API key (free tier available)
- A [Tavily](https://tavily.com) API key (free tier available)

## Setup

```bash
# 1. Clone and enter the project
git clone <repo-url>
cd WhitePaperAgents

# 2. Create and activate a virtual environment (optional but recommended)
python -m venv venv
venv\Scripts\activate      # Windows
source venv/bin/activate   # macOS/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure API keys
copy .env.example .env     # Windows
cp .env.example .env       # macOS/Linux
# Then edit .env and fill in your keys
```

**.env file:**
```
GOOGLE_API_KEY=your_google_api_key_here
TAVILY_API_KEY=your_tavily_api_key_here
```

## Usage

```bash
# Run with a topic argument
python main.py --topic "Impact of AI in Healthcare"

# Run interactively (prompts for topic)
python main.py
```

Output is saved to the `output/` directory as:
```
output/whitepaper_impact-of-ai-in-healthcare_20260507_143022.md
```

## Output Structure

Each whitepaper follows this format:

```markdown
# [Topic Title]
## Abstract
## Introduction
## [Section per research question]
## Conclusion
## References
```

Inline citations in the body text are proper markdown hyperlinks. All sources also appear in the References section.

## Project Structure

```
WhitePaperAgents/
├── main.py             # Entry point — --topic arg or interactive prompt
├── graph.py            # LangGraph StateGraph + ResearchState definition
├── agents/
│   ├── planner.py      # Topic → 4–5 research questions
│   ├── researcher.py   # Question → findings + sources (Tavily + Gemini)
│   └── writer.py       # All findings → whitepaper markdown
├── tools/
│   └── search.py       # Tavily search wrapper
├── prompts/
│   ├── planner.txt     # System prompt for Planner
│   ├── researcher.txt  # System prompt for Researcher (returns JSON)
│   └── writer.txt      # System prompt for Writer
├── output/             # Generated whitepapers saved here
├── .env.example        # API key template
└── requirements.txt
```

## Stack

| Layer | Tool |
|-------|------|
| Language | Python 3.11+ |
| Agent framework | LangGraph |
| LLM | Google Gemini (`gemini-2.5-flash`) via `langchain-google-genai` |
| Web search | Tavily API |
| Config | python-dotenv |
| Output | Markdown file |
