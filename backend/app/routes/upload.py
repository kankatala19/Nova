"""CSV upload endpoint."""
from __future__ import annotations

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.services.dataset_store import save_dataset
from app.services.preview import build_preview

router = APIRouter(tags=["upload"])


@router.post("/upload")
async def upload_csv(file: UploadFile = File(...)) -> dict:
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only .csv files are supported.")

    try:
        contents = await file.read()
        dataset_id, df = save_dataset(file.filename, contents)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:  # pragma: no cover - safety net
        raise HTTPException(status_code=500, detail=f"Failed to read CSV: {exc}") from exc

    return {
        "dataset_id": dataset_id,
        "filename": file.filename,
        "preview": build_preview(df),
    }
