from typing import Annotated, List, Optional, TypedDict
import operator

class AgentState(TypedDict):
    question: str
    df_context: str  # Schema summary
    selected_agents: List[str]
    insights: Annotated[List[str], operator.add]
    answers: Annotated[List[str], operator.add]
    chart: Optional[dict]
    table: Optional[dict]
    reasoning: str
    metadata: dict
