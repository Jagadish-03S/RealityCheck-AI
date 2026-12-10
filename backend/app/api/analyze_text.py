import time
import uuid
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from app.analyzers.text.verifier import verify_text_claims
from app.core.security import AuthenticatedUser, get_current_user
from app.database.supabase_client import get_supabase_admin

router = APIRouter(prefix="/api/analyze", tags=["Text Verification"])


class TextAnalysisRequest(BaseModel):
    text: str = Field(..., min_length=20, max_length=20000)


@router.post("/text")
async def analyze_text(
    payload: TextAnalysisRequest,
    user: AuthenticatedUser = Depends(get_current_user),
):
    supabase = get_supabase_admin()
    job_id = str(uuid.uuid4())
    start_ms = time.perf_counter()

    supabase.table("analysis_jobs").insert(
        {
            "id": job_id,
            "user_id": user.id,
            "analysis_type": "text",
            "status": "processing",
        }
    ).execute()

    try:
        result = await verify_text_claims(payload.text)
        elapsed_ms = int((time.perf_counter() - start_ms) * 1000)

        overall_assessment = (
            "Inconclusive"
            if result["verification_status"] == "unavailable" or not result["sources"]
            else "Sources retrieved for claim comparison"
        )
        uncertainty_level = (
            "unavailable" if result["verification_status"] == "unavailable" else "moderate"
        )

        supabase.table("text_analysis_results").insert(
            {
                "job_id": job_id,
                "user_id": user.id,
                "input_text": payload.text,
                "extracted_claims": result["claims"],
                "entities": result["entities"],
                "style_indicators": result["style_indicators"],
                "evidence_summary": result["evidence_summary"],
                "limitations": result["limitations"],
            }
        ).execute()

        if result["sources"]:
            supabase.table("verification_sources").insert(
                [
                    {
                        "job_id": job_id,
                        "user_id": user.id,
                        "claim_text": src["claim_text"],
                        "source_title": src["source_title"],
                        "source_url": src["source_url"],
                        "publication_date": src["publication_date"],
                        "alignment": src["alignment"],
                        "snippet": src["snippet"],
                    }
                    for src in result["sources"]
                ]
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
            "overall_assessment": overall_assessment,
            "uncertainty_level": uncertainty_level,
            "processing_time_ms": elapsed_ms,
            **result,
        }
    except Exception as exc:
        supabase.table("analysis_jobs").update(
            {"status": "failed", "error_message": str(exc)}
        ).eq("id", job_id).execute()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Text verification failed: {exc}",
        ) from exc
