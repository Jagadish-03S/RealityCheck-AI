from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from app.analyzers.cross_modal.consistency import (
    check_text_consistency,
    check_video_audio_sync,
)
from app.core.security import AuthenticatedUser, get_current_user

router = APIRouter(prefix="/api/cross-modal", tags=["Cross-Modal Consistency"])


class CrossModalRequest(BaseModel):
    frame_timeline: Optional[List[Dict[str, Any]]] = None
    vad_segments: Optional[List[Dict[str, float]]] = None
    caption_text: Optional[str] = None
    reference_text: Optional[str] = None
    pair_label: str = "media_text"


@router.post("/analyze")
async def analyze_cross_modal(
    payload: CrossModalRequest,
    user: AuthenticatedUser = Depends(get_current_user),
):
    results: List[Dict[str, Any]] = []

    if payload.frame_timeline is not None and payload.vad_segments is not None:
        results.append(check_video_audio_sync(payload.frame_timeline, payload.vad_segments))

    if payload.caption_text and payload.reference_text:
        results.append(
            check_text_consistency(
                payload.caption_text,
                payload.reference_text,
                pair_label=payload.pair_label,
            )
        )

    return {
        "user_id": user.id,
        "checks_run": len(results),
        "results": results,
    }
