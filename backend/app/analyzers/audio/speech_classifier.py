from typing import Any, Dict, Optional
from app.core.config import get_settings

_audio_pipe: Optional[Any] = None
_audio_model_id: Optional[str] = None
_audio_load_error: Optional[str] = None


def _get_audio_pipeline(model_id: str):
    global _audio_pipe, _audio_model_id, _audio_load_error
    if _audio_pipe is not None and _audio_model_id == model_id:
        return _audio_pipe, None
    if _audio_load_error is not None and _audio_model_id == model_id:
        return None, _audio_load_error

    try:
        from transformers import pipeline  # type: ignore

        _audio_pipe = pipeline("audio-classification", model=model_id)
        _audio_model_id = model_id
        _audio_load_error = None
        return _audio_pipe, None
    except Exception as exc:
        _audio_pipe = None
        _audio_model_id = model_id
        _audio_load_error = f"Model '{model_id}' could not be loaded: {exc}"
        return None, _audio_load_error


def classify_synthetic_speech(audio_path: str) -> Dict[str, Any]:
    """
    Run synthetic speech classification if AUDIO_SYNTHETIC_MODEL_ID is configured.
    Does not perform speaker identity verification.
    """
    settings = get_settings()
    model_id = settings.audio_synthetic_model_id

    if not model_id:
        return {
            "status": "unavailable",
            "model_name": None,
            "synthetic_speech_score": None,
            "predictions": [],
            "limitations": (
                "No AUDIO_SYNTHETIC_MODEL_ID configured. Spectral, VAD, and waveform analysis "
                "completed, but synthetic speech classification is unavailable. Speaker identity "
                "verification is not performed."
            ),
        }

    pipe, error = _get_audio_pipeline(model_id)
    if pipe is None:
        return {
            "status": "unavailable",
            "model_name": model_id,
            "synthetic_speech_score": None,
            "predictions": [],
            "reason": error,
            "limitations": "Configured audio model could not be loaded in this environment.",
        }

    preds = pipe(audio_path)
    score = None
    for p in preds:
        lbl = str(p.get("label", "")).lower()
        if any(k in lbl for k in ("fake", "spoof", "synthetic", "ai", "generated")):
            score = round(float(p.get("score", 0.0)), 4)
            break

    return {
        "status": "completed",
        "model_name": model_id,
        "synthetic_speech_score": score,
        "predictions": [
            {"label": str(p.get("label")), "score": round(float(p.get("score", 0.0)), 4)}
            for p in preds
        ],
        "limitations": (
            "Synthetic speech detectors are sensitive to codec compression, background noise, "
            "and unseen TTS/VC models. This system does not verify speaker identity."
        ),
    }
