from typing import Any, Dict, List, Optional
import cv2
from PIL import Image
from app.core.config import get_settings

_video_pipe: Optional[Any] = None
_video_model_id: Optional[str] = None
_video_load_error: Optional[str] = None


def _get_video_pipeline(model_id: str):
    global _video_pipe, _video_model_id, _video_load_error
    if _video_pipe is not None and _video_model_id == model_id:
        return _video_pipe, None
    if _video_load_error is not None and _video_model_id == model_id:
        return None, _video_load_error

    try:
        from transformers import pipeline  # type: ignore

        _video_pipe = pipeline("image-classification", model=model_id)
        _video_model_id = model_id
        _video_load_error = None
        return _video_pipe, None
    except Exception as exc:
        _video_pipe = None
        _video_model_id = model_id
        _video_load_error = f"Model '{model_id}' could not be loaded: {exc}"
        return None, _video_load_error


def analyze_sampled_frames(sampled_frames: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Analyze sampled video frames (and cropped faces when detected) using a configured deepfake model.
    Returns 'unavailable' if no model is configured or loadable.
    """
    settings = get_settings()
    model_id = settings.video_deepfake_model_id

    if not model_id:
        return {
            "status": "unavailable",
            "model_name": None,
            "frame_timeline": [
                {
                    "frame_index": f["frame_index"],
                    "timestamp_seconds": f["timestamp_seconds"],
                    "faces_detected": f["faces_detected"],
                    "suspicious_score": None,
                }
                for f in sampled_frames
            ],
            "suspicious_segments": [],
            "limitations": (
                "No VIDEO_DEEPFAKE_MODEL_ID configured. Video metadata, frame sampling, and face "
                "detection completed, but deepfake classification is unavailable."
            ),
        }

    pipe, error = _get_video_pipeline(model_id)
    if pipe is None:
        return {
            "status": "unavailable",
            "model_name": model_id,
            "reason": error,
            "frame_timeline": [
                {
                    "frame_index": f["frame_index"],
                    "timestamp_seconds": f["timestamp_seconds"],
                    "faces_detected": f["faces_detected"],
                    "suspicious_score": None,
                }
                for f in sampled_frames
            ],
            "suspicious_segments": [],
            "limitations": "Configured deepfake model could not be loaded in this environment.",
        }

    timeline: List[Dict[str, Any]] = []
    suspicious_segments: List[Dict[str, Any]] = []

    for f in sampled_frames:
        bgr = f["image_bgr"]
        if f["face_boxes"]:
            box = f["face_boxes"][0]
            x, y, w, h = box["x"], box["y"], box["w"], box["h"]
            crop = bgr[y : y + h, x : x + w]
        else:
            crop = bgr

        rgb = cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)
        pil_img = Image.fromarray(rgb)
        preds = pipe(pil_img)

        score = None
        for p in preds:
            lbl = str(p.get("label", "")).lower()
            if any(k in lbl for k in ("fake", "deepfake", "manipulated", "ai", "synthetic")):
                score = round(float(p.get("score", 0.0)), 4)
                break

        timeline.append(
            {
                "frame_index": f["frame_index"],
                "timestamp_seconds": f["timestamp_seconds"],
                "faces_detected": f["faces_detected"],
                "suspicious_score": score,
            }
        )

        if score is not None and score >= 0.7:
            suspicious_segments.append(
                {
                    "timestamp_seconds": f["timestamp_seconds"],
                    "frame_index": f["frame_index"],
                    "score": score,
                }
            )

    return {
        "status": "completed",
        "model_name": model_id,
        "frame_timeline": timeline,
        "suspicious_segments": suspicious_segments,
        "limitations": (
            "Frame-level deepfake classifiers may miss temporal inconsistencies across frames "
            "and can be affected by video compression artifacts."
        ),
    }
