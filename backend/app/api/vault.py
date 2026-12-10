from fastapi import APIRouter, Depends, HTTPException, status
from app.core.config import get_settings
from app.core.security import AuthenticatedUser, get_current_user
from app.database.supabase_client import get_supabase_admin
from app.utils.file_validation import compute_sha256

router = APIRouter(prefix="/api/vault", tags=["Digital Evidence Vault"])


@router.get("/evidence")
async def list_vault_evidence(user: AuthenticatedUser = Depends(get_current_user)):
    supabase = get_supabase_admin()
    resp = (
        supabase.table("uploaded_files")
        .select("*")
        .eq("user_id", user.id)
        .order("created_at", desc=True)
        .execute()
    )
    return {
        "evidence": resp.data or [],
        "custody_notice": (
            "Application-level SHA-256 hashes and audit logs support integrity tracking "
            "but do not alone establish a legally valid chain of custody."
        ),
    }


@router.post("/verify/{file_id}")
async def verify_evidence_integrity(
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
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Evidence file not found.")

    record = file_resp.data[0]
    file_bytes = supabase.storage.from_(settings.supabase_storage_bucket).download(
        record["storage_path"]
    )
    recomputed_hash = compute_sha256(file_bytes)
    integrity_valid = recomputed_hash == record["sha256_hash"]

    supabase.table("evidence_audit_logs").insert(
        {
            "user_id": user.id,
            "evidence_id": file_id,
            "action": "integrity_verification",
            "file_sha256": recomputed_hash,
            "details": {"integrity_valid": integrity_valid},
        }
    ).execute()

    return {
        "file_id": file_id,
        "recorded_sha256": record["sha256_hash"],
        "recomputed_sha256": recomputed_hash,
        "integrity_valid": integrity_valid,
        "custody_notice": "Application audit log recorded; not a legal chain of custody.",
    }


@router.get("/audit-logs")
async def get_audit_logs(user: AuthenticatedUser = Depends(get_current_user)):
    supabase = get_supabase_admin()
    resp = (
        supabase.table("evidence_audit_logs")
        .select("*")
        .eq("user_id", user.id)
        .order("created_at", desc=True)
        .limit(100)
        .execute()
    )
    return {"audit_logs": resp.data or []}
