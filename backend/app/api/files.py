import uuid
from pathlib import Path
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from app.core.config import get_settings
from app.core.security import AuthenticatedUser, get_current_user
from app.database.supabase_client import get_supabase_admin
from app.utils.file_validation import compute_sha256, detect_media_type

router = APIRouter(prefix="/api", tags=["Files"])


@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    user: AuthenticatedUser = Depends(get_current_user),
):
    settings = get_settings()
    if not file.filename:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Filename is required.")

    media_type = detect_media_type(file.filename, file.content_type)
    content = await file.read()
    file_size = len(content)

    max_bytes = settings.max_upload_size_mb * 1024 * 1024
    if file_size == 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Uploaded file is empty.")
    if file_size > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds maximum size of {settings.max_upload_size_mb} MB.",
        )

    sha256_hash = compute_sha256(content)
    ext = Path(file.filename).suffix.lower()
    file_id = str(uuid.uuid4())
    storage_path = f"{user.id}/{file_id}{ext}"

    supabase = get_supabase_admin()
    supabase.storage.from_(settings.supabase_storage_bucket).upload(
        path=storage_path,
        file=content,
        file_options={"content-type": file.content_type or "application/octet-stream"},
    )

    record = {
        "id": file_id,
        "user_id": user.id,
        "original_filename": file.filename,
        "storage_path": storage_path,
        "media_type": media_type,
        "mime_type": file.content_type or "application/octet-stream",
        "file_size_bytes": file_size,
        "sha256_hash": sha256_hash,
    }
    inserted = supabase.table("uploaded_files").insert(record).execute()

    return {
        "file": inserted.data[0] if inserted.data else record,
        "message": "File uploaded and validated successfully.",
    }


@router.get("/files")
async def list_files(user: AuthenticatedUser = Depends(get_current_user)):
    supabase = get_supabase_admin()
    resp = (
        supabase.table("uploaded_files")
        .select("*")
        .eq("user_id", user.id)
        .order("created_at", desc=True)
        .execute()
    )
    return {"files": resp.data or []}


@router.delete("/files/{file_id}")
async def delete_file(file_id: str, user: AuthenticatedUser = Depends(get_current_user)):
    settings = get_settings()
    supabase = get_supabase_admin()

    existing = (
        supabase.table("uploaded_files")
        .select("*")
        .eq("id", file_id)
        .eq("user_id", user.id)
        .execute()
    )
    if not existing.data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="File not found.")

    storage_path = existing.data[0]["storage_path"]
    supabase.storage.from_(settings.supabase_storage_bucket).remove([storage_path])
    supabase.table("uploaded_files").delete().eq("id", file_id).eq("user_id", user.id).execute()

    return {"deleted": True, "file_id": file_id}
