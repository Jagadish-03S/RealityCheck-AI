import uuid
from fastapi import APIRouter, Depends, HTTPException, Response, status
from app.core.config import get_settings
from app.core.security import AuthenticatedUser, get_current_user
from app.database.supabase_client import get_supabase_admin
from app.reports.pdf_generator import generate_forensic_pdf

router = APIRouter(prefix="/api/reports", tags=["Forensic Reports"])


@router.post("/generate/{analysis_id}")
async def generate_report(
    analysis_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
):
    settings = get_settings()
    supabase = get_supabase_admin()

    job_resp = (
        supabase.table("analysis_jobs")
        .select("*")
        .eq("id", analysis_id)
        .eq("user_id", user.id)
        .execute()
    )
    if not job_resp.data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analysis job not found.")

    job = job_resp.data[0]
    file_info = None
    if job.get("file_id"):
        f_resp = (
            supabase.table("uploaded_files")
            .select("*")
            .eq("id", job["file_id"])
            .eq("user_id", user.id)
            .execute()
        )
        file_info = f_resp.data[0] if f_resp.data else None

    table_map = {
        "image": "image_analysis_results",
        "video": "video_analysis_results",
        "audio": "audio_analysis_results",
        "text": "text_analysis_results",
    }
    details = None
    detail_table = table_map.get(job["analysis_type"])
    if detail_table:
        d_resp = (
            supabase.table(detail_table)
            .select("*")
            .eq("job_id", analysis_id)
            .eq("user_id", user.id)
            .execute()
        )
        details = d_resp.data[0] if d_resp.data else None

    report_id = str(uuid.uuid4())
    report_number = f"RC-{report_id[:8].upper()}"
    pdf_bytes = generate_forensic_pdf(report_number, job, file_info, details)
    storage_path = f"{user.id}/reports/{report_number}.pdf"

    supabase.storage.from_(settings.supabase_storage_bucket).upload(
        path=storage_path,
        file=pdf_bytes,
        file_options={"content-type": "application/pdf"},
    )

    record = {
        "id": report_id,
        "job_id": analysis_id,
        "user_id": user.id,
        "report_number": report_number,
        "pdf_storage_path": storage_path,
        "summary": {
            "overall_assessment": job.get("overall_assessment"),
            "uncertainty_level": job.get("uncertainty_level"),
            "analysis_type": job.get("analysis_type"),
        },
    }
    supabase.table("forensic_reports").insert(record).execute()
    return {"report": record}


@router.get("/{report_id}")
async def download_report(
    report_id: str,
    user: AuthenticatedUser = Depends(get_current_user),
):
    settings = get_settings()
    supabase = get_supabase_admin()

    resp = (
        supabase.table("forensic_reports")
        .select("*")
        .eq("id", report_id)
        .eq("user_id", user.id)
        .execute()
    )
    if not resp.data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found.")

    report = resp.data[0]
    pdf_bytes = supabase.storage.from_(settings.supabase_storage_bucket).download(
        report["pdf_storage_path"]
    )
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{report["report_number"]}.pdf"'
        },
    )
