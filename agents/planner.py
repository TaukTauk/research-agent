import re
from pathlib import Path
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage

MODEL = "gemini-2.5-flash"


def _load_prompt(name: str) -> str:
    path = Path(__file__).parent.parent / "prompts" / f"{name}.txt"
    return path.read_text(encoding="utf-8")


def _parse_numbered_list(text: str) -> list[str]:
    lines = text.strip().splitlines()
    questions = []
    for line in lines:
        line = line.strip()
        match = re.match(r"^\d+[\.\)]\s+(.+)$", line)
        if match:
            questions.append(match.group(1).strip())
    return questions


def planner_node(state: dict) -> dict:
    prompt = _load_prompt("planner")
    llm = ChatGoogleGenerativeAI(model=MODEL)
    response = llm.invoke([
        SystemMessage(content=prompt),
        HumanMessage(content=state["topic"]),
    ])
    questions = _parse_numbered_list(response.content)
    print(f"\n[Planner] Generated {len(questions)} research questions.")
    for i, q in enumerate(questions, 1):
        print(f"  {i}. {q}")
    return {"questions": questions}
