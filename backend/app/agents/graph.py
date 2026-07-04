from __future__ import annotations
import json
from typing import Any, Dict, List
from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
import pandas as pd

from app.agents.state import AgentState
from app.agents.insight_agent import InsightAgent
from app.agents.visualization_agent import VisualizationAgent
from app.agents.statistics_agent import StatisticsAgent
from app.agents.cleaning_agent import DataCleaningAgent
from app.config import get_settings

class DataNovaGraph:
    def __init__(self, df: pd.DataFrame):
        self.df = df
        settings = get_settings()
        self.llm = ChatOpenAI(
            model=settings.openai_model or "gpt-4o-mini",
            api_key=settings.openai_api_key,
            temperature=0
        )
        
        # Initialize sub-agents
        self.agents = {
            "insight": InsightAgent(),
            "visualization": VisualizationAgent(),
            "statistics": StatisticsAgent(),
            "cleaning": DataCleaningAgent()
        }

    def _safe_json(self, raw: str) -> dict:
        try:
            return json.loads(raw)
        except Exception:
            try:
                import re
                match = re.search(r"\{.*\}", raw, re.DOTALL)
                if match:
                    return json.loads(match.group(0))
                return {}
            except Exception:
                return {}

    async def router_node(self, state: AgentState) -> Dict[str, Any]:
        """Decide which agents to call."""
        system_prompt = f"""
        You are the Router Agent. Based on the question and schema, pick the best agents.
        Schema: {state['df_context']}
        
        Available: insight, visualization, statistics, cleaning.
        Return JSON: {{"selected_agents": ["..."], "reasoning": "..."}}
        """
        
        response = await self.llm.ainvoke([
            SystemMessage(content=system_prompt),
            HumanMessage(content=state['question'])
        ])
        
        res = self._safe_json(response.content)
        raw_agents = res.get("selected_agents", ["insight", "statistics"])
        
        # Normalize: only allow valid node names
        valid_nodes = ["insight", "visualization", "statistics", "cleaning"]
        normalized = [a.lower() for a in raw_agents if a.lower() in valid_nodes]
        
        if not normalized:
            normalized = ["insight"] # Fallback
            
        return {
            "selected_agents": normalized,
            "reasoning": res.get("reasoning", "Routing complete.")
        }

    async def insight_node(self, state: AgentState) -> Dict[str, Any]:
        if "insight" not in state["selected_agents"]: return {}
        res = await self.agents["insight"].process(self.df, state["question"])
        return {
            "insights": res.get("insights", []),
            "answers": [res.get("summary", "")]
        }

    async def visualization_node(self, state: AgentState) -> Dict[str, Any]:
        if "visualization" not in state["selected_agents"]: return {}
        res = await self.agents["visualization"].process(self.df, state["question"])
        return {
            "chart": res.get("chart"),
            "answers": [res.get("answer", "")] if res.get("answer") else []
        }

    async def statistics_node(self, state: AgentState) -> Dict[str, Any]:
        if "statistics" not in state["selected_agents"]: return {}
        res = await self.agents["statistics"].process(self.df, state["question"])
        return {
            "table": res.get("table"),
            "answers": [res.get("answer", "")] if res.get("answer") else []
        }

    async def cleaning_node(self, state: AgentState) -> Dict[str, Any]:
        if "cleaning" not in state["selected_agents"]: return {}
        res = await self.agents["cleaning"].process(self.df, state["question"])
        return {
            "answers": [res.get("answer", "")] if res.get("answer") else []
        }

    def build(self):
        workflow = StateGraph(AgentState)

        # Add nodes
        workflow.add_node("router", self.router_node)
        workflow.add_node("insight", self.insight_node)
        workflow.add_node("visualization", self.visualization_node)
        workflow.add_node("statistics", self.statistics_node)
        workflow.add_node("cleaning", self.cleaning_node)

        # Define edges
        workflow.set_entry_point("router")
        
        # In LangGraph, you cannot have multiple direct edges from a single node to different targets.
        # To run agents in parallel based on the router's decision, we use add_conditional_edges
        # that returns the list of selected agents.
        def route_to_agents(state: AgentState) -> List[str]:
            # Ensure we return at least one valid node to avoid graph errors
            agents = state.get("selected_agents", ["insight"])
            return agents if agents else ["insight"]

        workflow.add_conditional_edges(
            "router",
            route_to_agents,
            {
                "insight": "insight",
                "visualization": "visualization",
                "statistics": "statistics",
                "cleaning": "cleaning"
            }
        )
        
        # All converge to END
        workflow.add_edge("insight", END)
        workflow.add_edge("visualization", END)
        workflow.add_edge("statistics", END)
        workflow.add_edge("cleaning", END)

        return workflow.compile()
