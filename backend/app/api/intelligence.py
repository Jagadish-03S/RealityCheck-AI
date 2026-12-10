from collections import Counter
from fastapi import APIRouter, Depends
from app.core.security import AuthenticatedUser, get_current_user
from app.database.supabase_client import get_supabase_admin

router = APIRouter(prefix="/api/intelligence", tags=["Threat Intelligence"])


@router.get("/summary")
async def get_intelligence_summary(user: AuthenticatedUser = Depends(get_current_user)):
    """Privacy-preserving aggregated analytics scoped to the authenticated user."""
    supabase = get_supabase_admin()
    jobs = (
        supabase.table("analysis_jobs")
        .select("analysis_type, overall_assessment, status")
        .eq("user_id", user.id)
        .execute()
        .data
        or []
    )
    url_scans = (
        supabase.table("threat_intelligence_records")
        .select("domain")
        .eq("user_id", user.id)
        .execute()
        .data
        or []
    )

    by_type = Counter(j["analysis_type"] for j in jobs)
    by_assessment = Counter(j.get("overall_assessment") or "Pending" for j in jobs)
    top_domains = Counter(u["domain"] for u in url_scans).most_common(5)

    return {
        "total_analyses": len(jobs),
        "by_modality": dict(by_type),
        "by_assessment": dict(by_assessment),
        "scanned_domains": [{"domain": d, "count": c} for d, c in top_domains],
    }
