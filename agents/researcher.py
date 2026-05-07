import json
import re
from pathlib import Path
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage

from tools.search import search, format_search_results

MODEL = "gemini-2.5-flash"


def _load_prompt(name: str) -> str:
    path = Path(__file__).parent.parent / "prompts" / f"{name}.txt"
    return path.read_text(encoding="utf-8")


def _parse_json_response(text: str) -> dict:
    # Strip markdown code fences if Claude wraps the JSON
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\n?", "", text)
        text = re.sub(r"\n?```$", "", text)
    return json.loads(text.strip())


def researcher_node(state: dict) -> dict:
    prompt = _load_prompt("researcher")
    llm = ChatGoogleGenerativeAI(model=MODEL)
    results = []

    for i, question in enumerate(state["questions"], 1):
        print(f"\n[Researcher] Question {i}/{len(state['questions'])}: {question}")
        search_results = search(question)
        context = format_search_results(search_results)

        response = llm.invoke([
            SystemMessage(content=prompt),
            HumanMessage(content=f"Question: {question}\n\nSearch results:\n{context}"),
        ])

        try:
            parsed = _parse_json_response(response.content)
            findings = parsed.get("findings", [])
            sources = parsed.get("sources", [])
        except (json.JSONDecodeError, KeyError):
            findings = [response.content]
            sources = [r.get("url", "") for r in search_results if r.get("url")]

        print(f"  -> {len(findings)} findings, {len(sources)} sources")
        results.append({
            "question": question,
            "findings": findings,
            "sources": sources,
        })

    return {"research_results": results}
