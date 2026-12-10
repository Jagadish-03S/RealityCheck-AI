import os
import tempfile
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, status
from app.analyzers.provenance.c2pa_inspector import inspect_c2pa_provenance
from app.core.config import get_settings
from app.core.security import AuthenticatedUser, get_current_user
from app.database.supabase_client import get_supabase_admin

router = APIRouter(prefix="/api/provenance", tags=["Content Provenance"])


@router.post("/{file_id}")
async def check_provenance(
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
    suffix = Path(file_record["original_filename"]).suffix or ".bin"
    tmp_path = None
    try:
        file_bytes = supabase.storage.from_(settings.supabase_storage_bucket).download(
            file_record["storage_path"]
        )
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(file_bytes)
            tmp_path = tmp.name

        result = inspect_c2pa_provenance(tmp_path)

        supabase.table("provenance_records").insert(
            {
                "user_id": user.id,
                "file_id": file_id,
                "provenance_state": result["provenance_state"],
                "creator_info": result["creator_info"],
                "editing_history": result["editing_history"],
                "manifest_summary": result["manifest_summary"],
            }
        ).execute()

        return {"file": file_record, **result}
    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.remove(tmp_path)
