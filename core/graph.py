from langgraph.graph import StateGraph, END
from core.state import InterviewState
from core.nodes import (analyze_jd, get_question,
                         evaluate_answer, generate_report)

def should_continue(state: InterviewState) -> str:
    idx = state["current_question"]
    total = len(state["questions"])
    
    if idx >= total:
        return "report"      # Sagle questions done
    return "next_question"   # Pud question

def build_graph():
    graph = StateGraph(InterviewState)
    
    # Nodes add kar
    graph.add_node("analyze",  analyze_jd)
    graph.add_node("question", get_question)
    graph.add_node("evaluate", evaluate_answer)
    graph.add_node("report",   generate_report)
    
    # Entry
    graph.set_entry_point("analyze")
    
    # Edges
    graph.add_edge("analyze", "question")
    graph.add_edge("question", "evaluate")
    
    # Conditional — pud question ya report
    graph.add_conditional_edges(
        "evaluate",
        should_continue,
        {
            "next_question": "question",  # loop!
            "report": "report"
        }
    )
    graph.add_edge("report", END)
    
    return graph.compile()