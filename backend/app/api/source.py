import os
import tempfile
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, status
from PIL import Image
from app.analyzers.image.forensics import compute_perceptual_dhash
from app.core.config import get_settings
from app.core.security import AuthenticatedUser, get_current_user
from app.database.supabase_client import get_supabase_admin

router = APIRouter(prefix="/api/source", tags=["Source Investigation"])


def _hamming_distance_hex(h1: str, h2: str) -> int:
    try:
        return bin(int(h1, 16) ^ int(h2, 16)).count("1")
    except Exception:
        return 64


@router.post("/investigate/{file_id}")
async def investigate_source(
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
            detail="Source perceptual-hash investigation currently supports image files.",
        )

    suffix = Path(file_record["original_filename"]).suffix or ".jpg"
    tmp_path = None
    try:
        file_bytes = supabase.storage.from_(settings.supabase_storage_bucket).download(
            file_record["storage_path"]
        )
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(file_bytes)
            tmp_path = tmp.name

        with Image.open(tmp_path) as img:
            dhash = compute_perceptual_dhash(img)

        existing = (
            supabase.table("source_matches")
            .select("*")
            .eq("user_id", user.id)
            .neq("file_id", file_id)
            .execute()
        )
        internal_matches = []
        for row in existing.data or []:
            dist = _hamming_distance_hex(dhash, row["perceptual_hash"])
            if dist <= 10:
                internal_matches.append(
                    {
                        "file_id": row["file_id"],
                        "perceptual_hash": row["perceptual_hash"],
                        "hamming_distance": dist,
                        "similarity_score": round(1.0 - dist / 64.0, 3),
                    }
                )

        supabase.table("source_matches").insert(
            {
                "user_id": user.id,
                "file_id": file_id,
                "perceptual_hash": dhash,
                "match_type": "internal_duplicate",
                "similarity_score": 1.0,
            }
        ).execute()

        return {
            "file": file_record,
            "perceptual_dhash": dhash,
            "internal_matches": internal_matches,
            "external_search": {
                "status": "unconfigured",
                "note": "Configure an external reverse-image search API key (e.g., SERPAPI_KEY) to query public web sources. Earliest search results are not guaranteed to be the original source.",
            },
        }
    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.remove(tmp_path)
