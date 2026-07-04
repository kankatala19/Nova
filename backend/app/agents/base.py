from __future__ import annotations
import json
import re
from typing import Any
import pandas as pd
from openai import AsyncOpenAI
from app.config import get_settings

class BaseAgent:
    def __init__(self) -> None:
        settings = get_settings()
        self.model = settings.openai_model or "gpt-4o-mini"
        self.api_key = settings.openai_api_key
        self.client = AsyncOpenAI(api_key=self.api_key) if self.api_key else None

    def _safe_json(self, raw: str) -> dict:
        try:
            return json.loads(raw)
        except Exception:
            try:
                match = re.search(r"\{.*\}", raw, re.DOTALL)
                if match:
                    return json.loads(match.group(0))
                return {}
            except Exception:
                return {}
