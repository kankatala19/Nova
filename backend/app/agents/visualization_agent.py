from __future__ import annotations
from typing import Any
import pandas as pd
from app.agents.base import BaseAgent
from app.services.preview import schema_summary
from app.services.executor import run_analysis

SYSTEM_PROMPT = """
You are the Visualization Agent. Your ONLY job is to generate Python code using Plotly (px or go) to create an interactive chart.

Rules:
1. Define EXACTLY one function: def analyze(df):
2. The function MUST return a dictionary: {{ "chart": fig }}
3. Libraries pd, np, px, and go are ALREADY IMPORTED. DO NOT use 'import'.
4. Handle non-numerical data carefully! For correlations or means, use df.select_dtypes(include=[np.number]).
5. NEVER use exec, eval, open, or os.
6. Dataset schema: {schema}

Return JSON format:
{{
  "code": "def analyze(df): ..."
}}
"""

class VisualizationAgent(BaseAgent):
    async def process(self, df: pd.DataFrame, question: str) -> dict[str, Any]:
        if not self.client:
            return {"chart": None, "error": "API key missing"}
        
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT.format(schema=schema_summary(df))},
                {"role": "user", "content": f"Question: {question}"}
            ],
            response_format={"type": "json_object"},
            temperature=0.1
        )
        
        plan = self._safe_json(response.choices[0].message.content or "{}")
        code = plan.get("code", "")
        
        if not code:
            return {"chart": None, "error": "No code generated"}
            
        return run_analysis(code, df)
