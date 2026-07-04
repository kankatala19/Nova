from __future__ import annotations
from typing import Any
import pandas as pd
from app.agents.base import BaseAgent
from app.services.preview import schema_summary
from app.services.executor import run_analysis

SYSTEM_PROMPT = """
You are the Statistics Agent. Your goal is to perform numerical and statistical analysis.

Rules:
1. Define EXACTLY one function: def analyze(df):
2. The function MUST return a dictionary: {{ "answer": "...", "table": pd.DataFrame or None }}
3. Libraries pd and np are ALREADY IMPORTED. DO NOT use 'import'.
4. Handle non-numerical columns! Use df.select_dtypes(include=[np.number]) for math operations like mean or correlation.
5. NEVER use exec, eval, open, or os.
6. Focus on metrics and statistical significance.
7. Dataset schema: {schema}

Return JSON format:
{{
  "code": "def analyze(df): ..."
}}
"""

class StatisticsAgent(BaseAgent):
    async def process(self, df: pd.DataFrame, question: str) -> dict[str, Any]:
        if not self.client:
            return {"answer": "API key missing", "table": None}
            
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
            return {"answer": "Could not calculate statistics.", "table": None}
            
        return run_analysis(code, df)
