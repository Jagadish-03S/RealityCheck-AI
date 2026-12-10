from fastapi import APIRouter, Depends
from app.core.security import AuthenticatedUser, get_current_user
from app.database.supabase_client import get_supabase_admin

router = APIRouter(prefix="/api/graph", tags=["Evidence Graph"])


@router.get("")
async def get_evidence_graph(user: AuthenticatedUser = Depends(get_current_user)):
    """Return grounded nodes and edges for the user's cases, files, and analyses."""
    supabase = get_supabase_admin()
    cases = (
        supabase.table("investigation_cases")
        .select("id, case_number, title, status")
        .eq("user_id", user.id)
        .execute()
        .data
        or []
    )
    files = (
        supabase.table("uploaded_files")
        .select("id, original_filename, media_type")
        .eq("user_id", user.id)
        .execute()
        .data
        or []
    )
    jobs = (
        supabase.table("analysis_jobs")
        .select("id, file_id, analysis_type, overall_assessment")
        .eq("user_id", user.id)
        .execute()
        .data
        or []
    )

    nodes = []
    edges = []

    for c in cases:
        nodes.append({"id": f"case:{c['id']}", "label": c["case_number"], "type": "case", "meta": c})
    for f in files:
        nodes.append(
            {"id": f"file:{f['id']}", "label": f["original_filename"], "type": "file", "meta": f}
        )
    for j in jobs:
        j_id = f"job:{j['id']}"
        nodes.append(
            {
                "id": j_id,
                "label": f"{j['analysis_type'].upper()}: {j.get('overall_assessment') or 'pending'}",
                "type": "analysis",
                "meta": j,
            }
        )
        if j.get("file_id"):
            edges.append({"source": f"file:{j['file_id']}", "target": j_id, "label": "analyzed_by"})

    return {"nodes": nodes, "edges": edges}
