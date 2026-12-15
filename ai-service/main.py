from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import JSONResponse

import labels
from classifiers import ModelUnavailableError, build_classifier

from config import (
    BOX_THRESHOLD,
    MAX_UPLOAD_SIZE,
    MODEL_ID,
    TEXT_THRESHOLD,
    get_waste_categories,
)
from models.waste_model import WasteDetector
from services.image_recognition import InvalidImageError, recognize_waste, validate_and_load_image


app = FastAPI(
    title="DechetsMasters AI",
    description="Waste classification and open-set detection service",
    version="1.0.0",
)

detector = WasteDetector(
    model_id=MODEL_ID,
    box_threshold=BOX_THRESHOLD,
    text_threshold=TEXT_THRESHOLD,
)

# Classifieur utilise par /predict : mock ou vrai modele selon AI_BACKEND (voir README_MODELE.md)
classifier = build_classifier(detector)


@app.get("/health")
def health() -> dict:
    return {
        "status": "ok",
        "model": MODEL_ID,
        "model_loaded": detector.ready,
        "device": detector.device if detector.ready else "not-loaded",
        "classifier": classifier.describe(),
    }


@app.post("/detect")
async def detect(
    file: UploadFile = File(...),
    categories: str | None = Form(default=None),
) -> JSONResponse:
    if not file.filename:
        raise HTTPException(status_code=400, detail="An image file is required")

    content = await file.read(MAX_UPLOAD_SIZE + 1)
    if len(content) > MAX_UPLOAD_SIZE:
        raise HTTPException(
            status_code=413,
            detail="The image exceeds the configured upload size",
        )

    selected_categories = (
        [category.strip() for category in categories.split(",") if category.strip()]
        if categories
        else get_waste_categories()
    )
    if not selected_categories:
        raise HTTPException(status_code=400, detail="At least one waste category is required")
    if len(selected_categories) > 20 or any(len(category) > 80 for category in selected_categories):
        raise HTTPException(status_code=400, detail="The category list exceeds the allowed limits")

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


@app.post("/predict")
async def predict(file: UploadFile = File(...)) -> JSONResponse:
    """Contrat du Sprint 3 : { label, confidence, slug }.

    `slug` est la carte correspondante d'apres labels_mapping.json, ou null si la classe est
    inconnue (le backend PHP propose alors la correction manuelle).
    """
    content = await file.read(MAX_UPLOAD_SIZE + 1)
    if len(content) > MAX_UPLOAD_SIZE:
        raise HTTPException(status_code=413, detail="The image exceeds the configured upload size")

    try:
        image = validate_and_load_image(content, file.content_type)
    except InvalidImageError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

    try:
        prediction = classifier.predict(image, hint=file.filename)
    except ModelUnavailableError as error:
        raise HTTPException(status_code=503, detail=f"Model unavailable: {error}") from error
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Inference failed: {type(error).__name__}",
        ) from error

    return JSONResponse(
        content={
            "label": prediction.label,
            "confidence": round(prediction.confidence, 4),
            "slug": labels.slug_for(prediction.label),
            "backend": classifier.name,
        }
    )
