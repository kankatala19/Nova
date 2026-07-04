from __future__ import annotations
from typing import Any
import pandas as pd
from app.agents.base import BaseAgent
from app.agents.graph import DataNovaGraph
from app.services.preview import schema_summary

class Orchestrator(BaseAgent):
    async def answer(self, df: pd.DataFrame, question: str) -> dict[str, Any]:
        if not self.client:
            return {"answer": "API key missing", "insights": [], "chart": None, "table": None}

        # 1. Initialize Graph
        graph_manager = DataNovaGraph(df)
        app = graph_manager.build()
        
        # 2. Initial State
        initial_state = {
            "question": question,
            "df_context": schema_summary(df),
            "selected_agents": [],
            "insights": [],
            "answers": [],
            "chart": None,
            "table": None,
            "reasoning": "",
            "metadata": {}
        }
        
        # 3. Run Graph
        final_state = await app.ainvoke(initial_state)
        
        # 4. Consolidate results for frontend
        combined_answer = "\n\n".join(filter(None, final_state.get("answers", [])))
        
        if not combined_answer and not final_state.get("chart") and not final_state.get("table"):
            combined_answer = "The agents could not find a specific answer, but here is what they explored."

        return {
            "answer": combined_answer,
            "insights": final_state.get("insights", []),
            "chart": final_state.get("chart"),
            "table": final_state.get("table"),
            "metadata": {
                "agents_used": final_state.get("selected_agents", []),
                "reasoning": final_state.get("reasoning", "")
            }
        }
