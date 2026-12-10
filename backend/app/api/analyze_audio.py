import os
import tempfile
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, status
from app.analyzers.audio.forensics import analyze_audio_features
from app.analyzers.audio.speech_classifier import classify_synthetic_speech
from app.core.config import get_settings
from app.core.security import AuthenticatedUser, get_current_user
from app.database.supabase_client import get_supabase_admin

router = APIRouter(prefix="/api/analyze", tags=["Audio Analysis"])


def _determine_audio_assessment(speech_result: dict) -> tuple[str, str]:
    if speech_result.get("status") != "completed":
        return "Inconclusive", "unavailable"
    score = speech_result.get("synthetic_speech_score")
    if score is None:
        return "Inconclusive", "high"
    if score >= 0.75:
        return "Suspicious synthetic-media indicators", "moderate"
    if score <= 0.25:
        return "No strong manipulation indicators detected", "low"
    return "Inconclusive", "high"


@router.post("/audio/{file_id}")
async def analyze_audio(
    file_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
):
    settings = get_settings()
    supabase = get_supabase_admin()

    file_resp = (
        supabase.table("uploaded_files")
        .select("*")
        .eq("id", file_id)
        .eq("user_id", user.id)
        .execute()
    )
    if not file_resp.data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="File not found.")

    file_record = file_resp.data[0]
    if file_record["media_type"] != "audio":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Selected file is not an audio file.",
        )

    job_id = str(uuid.uuid4())
    start_ms = time.perf_counter()

    supabase.table("analysis_jobs").insert(
        {
            "id": job_id,
            "user_id": user.id,
            "file_id": file_id,
            "analysis_type": "audio",
            "status": "processing",
        }
    ).execute()

    suffix = Path(file_record["original_filename"]).suffix or ".wav"
    tmp_path = None
    try:
        file_bytes = supabase.storage.from_(settings.supabase_storage_bucket).download(
            file_record["storage_path"]
        )
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(file_bytes)
            tmp_path = tmp.name

        features = analyze_audio_features(tmp_path)
        speech_result = classify_synthetic_speech(tmp_path)
        overall_assessment, uncertainty_level = _determine_audio_assessment(speech_result)
        elapsed_ms = int((time.perf_counter() - start_ms) * 1000)

        supabase.table("audio_analysis_results").insert(
            {
                "job_id": job_id,
                "user_id": user.id,
                "model_name": speech_result.get("model_name") or "unavailable",
                "duration_seconds": features["duration_seconds"],
                "sample_rate": features["sample_rate"],
                "spectral_features": features["spectral_features"],
                "vad_segments": features["vad_segments"],
                "synthetic_speech_score": speech_result.get("synthetic_speech_score"),
                "limitations": speech_result.get("limitations"),
            }
        ).execute()

        supabase.table("analysis_jobs").update(
            {
                "status": "completed",
                "overall_assessment": overall_assessment,
                "uncertainty_level": uncertainty_level,
                "processing_time_ms": elapsed_ms,
                "completed_at": datetime.now(timezone.utc).isoformat(),
            }
        ).eq("id", job_id).execute()

        return {
            "job_id": job_id,
            "file": file_record,
            "overall_assessment": overall_assessment,
            "uncertainty_level": uncertainty_level,
            "processing_time_ms": elapsed_ms,
            "audio_features": features,
            "speech_classification": speech_result,
        }
    except Exception as exc:
        supabase.table("analysis_jobs").update(
            {"status": "failed", "error_message": str(exc)}
        ).eq("id", job_id).execute()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Audio analysis failed: {exc}",
        ) from exc
    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.remove(tmp_path)
