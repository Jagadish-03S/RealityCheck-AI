import os
import tempfile
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, status
from app.analyzers.video.deepfake_classifier import analyze_sampled_frames
from app.analyzers.video.processor import extract_sampled_frames
from app.core.config import get_settings
from app.core.security import AuthenticatedUser, get_current_user
from app.database.supabase_client import get_supabase_admin

router = APIRouter(prefix="/api/analyze", tags=["Video Analysis"])


def _determine_video_assessment(deepfake_result: dict) -> tuple[str, str]:
    if deepfake_result.get("status") != "completed":
        return "Inconclusive", "unavailable"

    scores = [
        f["suspicious_score"]
        for f in deepfake_result.get("frame_timeline", [])
        if f.get("suspicious_score") is not None
    ]
    if not scores:
        return "Inconclusive", "high"

    avg_score = sum(scores) / len(scores)
    suspicious_count = len(deepfake_result.get("suspicious_segments", []))
    if suspicious_count >= 2 or avg_score >= 0.7:
        return "Suspicious synthetic-media indicators", "moderate"
    if avg_score <= 0.25 and suspicious_count == 0:
        return "No strong manipulation indicators detected", "low"
    return "Inconclusive", "high"


@router.post("/video/{file_id}")
async def analyze_video(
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
    if file_record["media_type"] != "video":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Selected file is not a video.",
        )

    job_id = str(uuid.uuid4())
    start_ms = time.perf_counter()

    supabase.table("analysis_jobs").insert(
        {
            "id": job_id,
            "user_id": user.id,
            "file_id": file_id,
            "analysis_type": "video",
            "status": "processing",
        }
    ).execute()

    suffix = Path(file_record["original_filename"]).suffix or ".mp4"
    tmp_path = None
    try:
        file_bytes = supabase.storage.from_(settings.supabase_storage_bucket).download(
            file_record["storage_path"]
        )
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(file_bytes)
            tmp_path = tmp.name

        extraction = extract_sampled_frames(tmp_path)
        deepfake_result = analyze_sampled_frames(extraction["sampled_frames"])
        overall_assessment, uncertainty_level = _determine_video_assessment(deepfake_result)
        elapsed_ms = int((time.perf_counter() - start_ms) * 1000)

        supabase.table("video_analysis_results").insert(
            {
                "job_id": job_id,
                "user_id": user.id,
                "model_name": deepfake_result.get("model_name") or "unavailable",
                "duration_seconds": extraction["duration_seconds"],
                "fps": extraction["fps"],
                "frames_sampled": extraction["frames_sampled"],
                "faces_detected": extraction["faces_detected"],
                "frame_timeline": deepfake_result["frame_timeline"],
                "suspicious_segments": deepfake_result["suspicious_segments"],
                "limitations": deepfake_result.get("limitations"),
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
            "video_metadata": {
                "duration_seconds": extraction["duration_seconds"],
                "fps": extraction["fps"],
                "resolution": extraction["resolution"],
                "frames_sampled": extraction["frames_sampled"],
                "faces_detected": extraction["faces_detected"],
            },
            "deepfake_analysis": deepfake_result,
        }
    except Exception as exc:
        supabase.table("analysis_jobs").update(
            {"status": "failed", "error_message": str(exc)}
        ).eq("id", job_id).execute()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Video analysis failed: {exc}",
        ) from exc
    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.remove(tmp_path)
