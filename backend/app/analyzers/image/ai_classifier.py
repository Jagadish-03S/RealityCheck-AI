from typing import Any, Dict, Optional
from PIL import Image
from app.core.config import get_settings

_classifier_pipeline: Optional[Any] = None
_classifier_model_id: Optional[str] = None
_classifier_load_error: Optional[str] = None


def _get_pipeline(model_id: str):
    global _classifier_pipeline, _classifier_model_id, _classifier_load_error
    if _classifier_pipeline is not None and _classifier_model_id == model_id:
        return _classifier_pipeline, None
    if _classifier_load_error is not None and _classifier_model_id == model_id:
        return None, _classifier_load_error

    try:
        from transformers import pipeline  # type: ignore

        _classifier_pipeline = pipeline("image-classification", model=model_id)
        _classifier_model_id = model_id
        _classifier_load_error = None
        return _classifier_pipeline, None
    except Exception as exc:
        _classifier_pipeline = None
        _classifier_model_id = model_id
        _classifier_load_error = f"Model '{model_id}' could not be loaded: {exc}"
        return None, _classifier_load_error


def classify_ai_generated_image(image_path: str) -> Dict[str, Any]:
    """
    Run pretrained AI-generated image classification.
    Returns explicit 'unavailable' status if model or runtime is missing; never fabricates scores.
    """
    settings = get_settings()
    model_id = settings.image_ai_model_id

    if not model_id:
        return {
            "status": "unavailable",
            "model_name": None,
            "ai_generated_score": None,
            "predictions": [],
            "limitations": "No IMAGE_AI_MODEL_ID configured.",
        }

    pipe, error = _get_pipeline(model_id)
    if pipe is None:
        return {
            "status": "unavailable",
            "model_name": model_id,
            "ai_generated_score": None,
            "predictions": [],
            "reason": error,
            "limitations": "Model unavailable in current environment. Forensic indicators (EXIF, ELA, noise) are still reported.",
        }

    with Image.open(image_path) as img:
        rgb_img = img.convert("RGB")
        results = pipe(rgb_img)

    ai_score = None
    for item in results:
        label = str(item.get("label", "")).lower()
        if any(k in label for k in ("artificial", "ai", "fake", "synthetic", "generated")):
            ai_score = float(item.get("score", 0.0))
            break

    return {
        "status": "completed",
        "model_name": model_id,
        "model_source": f"https://huggingface.co/{model_id}",
        "ai_generated_score": round(ai_score, 4) if ai_score is not None else None,
        "predictions": [
            {"label": str(r.get("label")), "score": round(float(r.get("score", 0.0)), 4)}
            for r in results
        ],
        "limitations": (
            "Pretrained image classifiers reflect their training distribution and may misclassify "
            "heavily edited, compressed, or out-of-distribution images. Scores are uncalibrated "
            "indicators, not definitive proof."
        ),
    }
