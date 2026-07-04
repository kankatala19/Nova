"""Natural-language analysis endpoint."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.agents.orchestrator import Orchestrator
from app.services.dataset_store import load_dataset

router = APIRouter(tags=["analyze"])
_agent = Orchestrator()


class AnalyzeRequest(BaseModel):
    dataset_id: str = Field(..., description="ID returned by /upload")
    question: str = Field(..., min_length=1, max_length=2000)


@router.post("/analyze")
async def analyze(req: AnalyzeRequest) -> dict:
    try:
        df = load_dataset(req.dataset_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    try:
        result = await _agent.answer(df, req.question)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {exc}") from exc

    return result
