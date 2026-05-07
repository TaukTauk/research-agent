from typing import TypedDict
from langgraph.graph import StateGraph, END

from agents.planner import planner_node
from agents.researcher import researcher_node
from agents.writer import writer_node


class ResearchState(TypedDict):
    topic: str
    questions: list[str]
    research_results: list[dict]
    whitepaper: str


def build_graph():
    graph = StateGraph(ResearchState)

    graph.add_node("planner", planner_node)
    graph.add_node("researcher", researcher_node)
    graph.add_node("writer", writer_node)

    graph.set_entry_point("planner")
    graph.add_edge("planner", "researcher")
    graph.add_edge("researcher", "writer")
    graph.add_edge("writer", END)

    return graph.compile()
