from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from app.core.security import AuthenticatedUser, get_current_user
from app.database.supabase_client import get_supabase_admin

router = APIRouter(prefix="/api/analysis", tags=["Analysis History"])


@router.get("/history")
async def get_analysis_history(
    analysis_type: Optional[str] = Query(default=None),
    assessment: Optional[str] = Query(default=None),
    user: AuthenticatedUser = Depends(get_current_user),
):
    supabase = get_supabase_admin()
    query = (
        supabase.table("analysis_jobs")
        .select("*")
        .eq("user_id", user.id)
        .order("created_at", desc=True)
        .limit(100)
    )
    if analysis_type:
        query = query.eq("analysis_type", analysis_type)
    if assessment:
        query = query.eq("overall_assessment", assessment)

    resp = query.execute()
    return {"analyses": resp.data or []}


@router.get("/{analysis_id}")
async def get_analysis_detail(
    analysis_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
):
    supabase = get_supabase_admin()
    job_resp = (
        supabase.table("analysis_jobs")
        .select("*")
        .eq("id", analysis_id)
        .eq("user_id", user.id)
        .execute()
    )
    if not job_resp.data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analysis not found.")

    job = job_resp.data[0]
    table_map = {
        "image": "image_analysis_results",
        "video": "video_analysis_results",
        "audio": "audio_analysis_results",
        "text": "text_analysis_results",
    }
    detail_table = table_map.get(job["analysis_type"])
    details = None
    if detail_table:
        d_resp = (
            supabase.table(detail_table)
            .select("*")
            .eq("job_id", analysis_id)
            .eq("user_id", user.id)
            .execute()
        )
        details = d_resp.data[0] if d_resp.data else None

    return {"job": job, "details": details}


@router.delete("/{analysis_id}")
async def delete_analysis(
    analysis_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
):
    supabase = get_supabase_admin()
    existing = (
        supabase.table("analysis_jobs")
        .select("id")
        .eq("id", analysis_id)
        .eq("user_id", user.id)
        .execute()
    )
    if not existing.data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analysis not found.")

    supabase.table("analysis_jobs").delete().eq("id", analysis_id).eq("user_id", user.id).execute()
    return {"deleted": True, "analysis_id": analysis_id}
