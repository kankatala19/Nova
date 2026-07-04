from __future__ import annotations
from typing import Any
import pandas as pd
from app.agents.base import BaseAgent
from app.services.preview import schema_summary

SYSTEM_PROMPT = """
You are the Insight Agent. Your goal is to provide high-level qualitative insights and interpretations of the data based on the user's question.
Focus on "Why" and "So What".

Dataset schema:
{schema}

Return your response in JSON format:
{{
  "insights": ["insight 1", "insight 2", ...],
  "summary": "overall summary of what the data might suggest regarding the question"
}}
"""

class InsightAgent(BaseAgent):
    async def process(self, df: pd.DataFrame, question: str) -> dict[str, Any]:
        if not self.client:
            return {"insights": ["API key missing"], "summary": "N/A"}
        
        prompt = f"User question: {question}\nData Preview:\n{df.head(5).to_string()}"
        
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT.format(schema=schema_summary(df))},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"},
            temperature=0.3
        )
        
        return self._safe_json(response.choices[0].message.content or "{}")
