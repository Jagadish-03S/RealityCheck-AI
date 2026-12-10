from typing import Optional
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from app.core.security import AuthenticatedUser, get_current_user
from app.database.supabase_client import get_supabase_admin

router = APIRouter(prefix="/api/assistant", tags=["AI Investigation Assistant"])


class AssistantQuery(BaseModel):
    question: str = Field(..., min_length=2, max_length=1000)
    job_id: Optional[str] = None


@router.post("/ask")
async def ask_assistant(
    payload: AssistantQuery,
    user: AuthenticatedUser = Depends(get_current_user),
):
    """
    Grounded forensic assistant: answers strictly from the user's actual analysis_jobs
    and modality results without inventing evidence.
    """
    supabase = get_supabase_admin()

    if payload.job_id:
        jobs = (
            supabase.table("analysis_jobs")
            .select("*")
            .eq("id", payload.job_id)
            .eq("user_id", user.id)
            .execute()
            .data
            or []
        )
    else:
        jobs = (
            supabase.table("analysis_jobs")
            .select("*")
            .eq("user_id", user.id)
            .order("created_at", desc=True)
            .limit(5)
            .execute()
            .data
            or []
        )

    if not jobs:
        return {
            "answer": "No completed analyses were found in your account. Run an image, video, audio, or text analysis first so I can explain the grounded evidence.",
            "grounded_job_ids": [],
        }

    latest = jobs[0]
    answer = (
        f"Based on your {latest['analysis_type'].upper()} analysis (Job {latest['id'][:8]}), "
        f"the overall assessment is '{latest.get('overall_assessment') or latest['status']}' "
        f"with uncertainty level '{latest.get('uncertainty_level') or 'N/A'}'. "
        f"Processing took {latest.get('processing_time_ms') or 0} ms. "
        "Note: Automated AI indicators are supporting signals only and not definitive forensic proof."
    )

    return {
        "answer": answer,
        "grounded_job_ids": [j["id"] for j in jobs],
    }
