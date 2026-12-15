from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import JSONResponse

from config import (
    BOX_THRESHOLD,
    MODEL_ID,
    TEXT_THRESHOLD,
    get_waste_categories,
)
from models.waste_model import WasteDetector
from services.image_recognition import InvalidImageError, recognize_waste


app = FastAPI(
    title="DechetsMasters AI",
    description="GroundingDINO open-set waste detection service",
    version="1.0.0",
)

detector = WasteDetector(
    model_id=MODEL_ID,
    box_threshold=BOX_THRESHOLD,
    text_threshold=TEXT_THRESHOLD,
)


@app.get("/health")
def health() -> dict:
    return {
        "status": "ok",
        "model": MODEL_ID,
        "model_loaded": detector.ready,
        "device": detector.device if detector.ready else "not-loaded",
    }


@app.post("/detect")
async def detect(file: UploadFile = File(...), categories: str | None = None) -> JSONResponse:
    if not file.filename:
        raise HTTPException(status_code=400, detail="An image file is required")

    content = await file.read()
    selected_categories = (
        [category.strip() for category in categories.split(",") if category.strip()]
        if categories
        else get_waste_categories()
    )

    try:
        result = recognize_waste(
            detector=detector,
            content=content,
            content_type=file.content_type,
            categories=selected_categories,
        )
    except InvalidImageError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"GroundingDINO inference failed: {type(error).__name__}",
        ) from error

    return JSONResponse(content=result)