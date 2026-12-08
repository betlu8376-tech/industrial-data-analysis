from typing import NotRequired, TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.constants import START, END
from langgraph.graph import StateGraph
from langgraph.types import interrupt

from maintenance_workflow import route_question

class MaintenanceState(TypedDict):
    question: str
    route: NotRequired[str]
    evidence: list[dict]
    answer: NotRequired[str]
    approved: NotRequired[bool]

def build_graph(sql_handler,rag_handler,answer_handler):
    def classify(state: MaintenanceState):
        question = state["question"]
        route = route_question(question)
        return {"route": route}
    def collect_sql(state: MaintenanceState):
        question = state["question"]
        evidence = sql_handler(question)
        return {"evidence": evidence}
    def collect_rag(state: MaintenanceState):
        question = state["question"]
        evidence = rag_handler(question)
        return {"evidence": evidence}
    def collect_answer(state: MaintenanceState):

        answer = answer_handler(state)
        return {"answer": answer}
    def review_evidence(state: MaintenanceState):
        reviewed_data={"question": state["question"], "evidence": state["evidence"]}
        approved=interrupt(reviewed_data)
        return {"approved": approved}

    builder = StateGraph(MaintenanceState)
    builder.add_node("classify", classify)
    builder.add_node("collect_sql", collect_sql)
    builder.add_node("collect_rag", collect_rag)
    builder.add_node("collect_answer", collect_answer)
    builder.add_node("review_evidence", review_evidence)

    builder.add_edge(START,"classify")

    route_to_node={"sql":"collect_sql","rag":"collect_rag","clarify":END}

    builder.add_conditional_edges(
        "classify", lambda state: state["route"], route_to_node
    )
    approved={True:"collect_answer",False:END}
    builder.add_conditional_edges(
        "review_evidence", lambda state: state["approved"], approved
    )
    builder.add_edge("collect_sql","review_evidence")

    builder.add_edge("collect_rag","review_evidence")

    builder.add_edge("collect_answer",END)

    return builder.compile(checkpointer=InMemorySaver())
