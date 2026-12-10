import os
import tempfile
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, status
from app.analyzers.image.ai_classifier import classify_ai_generated_image
from app.analyzers.image.forensics import run_image_forensics
from app.core.config import get_settings
from app.core.security import AuthenticatedUser, get_current_user
from app.database.supabase_client import get_supabase_admin

router = APIRouter(prefix="/api/analyze", tags=["Image Analysis"])


def _determine_assessment(ai_result: dict, forensics: dict) -> tuple[str, str]:
    ai_score = ai_result.get("ai_generated_score")
    noise_cv = forensics.get("noise_analysis", {}).get("coefficient_of_variation", 0.0)

    if ai_result.get("status") != "completed" or ai_score is None:
        return "Inconclusive", "high"

    if ai_score >= 0.75:
        return "Potentially AI-generated", "moderate"
    if noise_cv >= 0.85:
        return "Possible manipulation detected", "moderate"
    if ai_score <= 0.25:
        return "No strong manipulation indicators detected", "low"
    return "Inconclusive", "high"


@router.post("/image/{file_id}")
async def analyze_image(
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
    if file_record["media_type"] != "image":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Selected file is not an image.",
        )

    job_id = str(uuid.uuid4())
    start_ms = time.perf_counter()

    supabase.table("analysis_jobs").insert(
        {
            "id": job_id,
            "user_id": user.id,
            "file_id": file_id,
            "analysis_type": "image",
            "status": "processing",
        }
    ).execute()

    suffix = Path(file_record["original_filename"]).suffix or ".jpg"
    tmp_path = None
    try:
        file_bytes = supabase.storage.from_(settings.supabase_storage_bucket).download(
            file_record["storage_path"]
        )
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(file_bytes)
            tmp_path = tmp.name

        forensics = run_image_forensics(tmp_path)
        ai_result = classify_ai_generated_image(tmp_path)
        overall_assessment, uncertainty_level = _determine_assessment(ai_result, forensics)

        elapsed_ms = int((time.perf_counter() - start_ms) * 1000)

        supabase.table("image_analysis_results").insert(
            {
                "job_id": job_id,
                "user_id": user.id,
                "model_name": ai_result.get("model_name") or "unavailable",
                "ai_generated_score": ai_result.get("ai_generated_score"),
                "exif_data": forensics["exif_data"],
                "dimensions": forensics["dimensions"],
                "ela_summary": {
                    k: v
                    for k, v in forensics["ela_summary"].items()
                    if k != "heatmap_base64_png"
                },
                "noise_analysis": forensics["noise_analysis"],
                "limitations": ai_result.get("limitations"),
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
            "ai_classification": ai_result,
            "forensics": forensics,
        }
    except Exception as exc:
        supabase.table("analysis_jobs").update(
            {"status": "failed", "error_message": str(exc)}
        ).eq("id", job_id).execute()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Image analysis failed: {exc}",
        ) from exc
    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.remove(tmp_path)
