import re
from datetime import datetime
from pathlib import Path
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage

MODEL = "gemini-2.5-flash"


def _load_prompt(name: str) -> str:
    path = Path(__file__).parent.parent / "prompts" / f"{name}.txt"
    return path.read_text(encoding="utf-8")


def _format_research_results(results: list[dict]) -> str:
    sections = []
    for r in results:
        findings_text = "\n".join(f"- {f}" for f in r["findings"])
        sources_text = "\n".join(r["sources"])
        sections.append(
            f"Research Question: {r['question']}\n\nFindings:\n{findings_text}\n\nSources:\n{sources_text}"
        )
    return "\n\n---\n\n".join(sections)


def _slugify(topic: str) -> str:
    slug = topic.lower()
    slug = re.sub(r"[^a-z0-9\s-]", "", slug)
    slug = re.sub(r"\s+", "-", slug.strip())
    return slug[:60]


def _save_whitepaper(topic: str, content: str) -> str:
    output_dir = Path(__file__).parent.parent / "output"
    output_dir.mkdir(exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"whitepaper_{_slugify(topic)}_{timestamp}.md"
    filepath = output_dir / filename
    filepath.write_text(content, encoding="utf-8")
    return str(filepath)


def writer_node(state: dict) -> dict:
    print("\n[Writer] Synthesizing whitepaper...")
    prompt = _load_prompt("writer")
    llm = ChatGoogleGenerativeAI(model=MODEL)
    context = _format_research_results(state["research_results"])

    response = llm.invoke([
        SystemMessage(content=prompt),
        HumanMessage(content=f"Topic: {state['topic']}\n\n{context}"),
    ])

    whitepaper = response.content
    filepath = _save_whitepaper(state["topic"], whitepaper)
    print(f"[Writer] Whitepaper saved to: {filepath}")

    return {"whitepaper": whitepaper}
