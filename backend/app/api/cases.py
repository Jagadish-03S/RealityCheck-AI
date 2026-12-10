import uuid
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from app.core.security import AuthenticatedUser, get_current_user
from app.database.supabase_client import get_supabase_admin

router = APIRouter(prefix="/api/cases", tags=["Investigation Cases"])


class CreateCaseRequest(BaseModel):
    title: str = Field(..., min_length=3, max_length=200)
    description: Optional[str] = None
    tags: List[str] = []


class UpdateCaseStatusRequest(BaseModel):
    status: str = Field(
        ...,
        pattern="^(New|Under Investigation|Evidence Collected|Reviewed|Closed)$",
    )


class AddCaseEvidenceRequest(BaseModel):
    evidence_type: str = Field(..., pattern="^(file|url|text|analysis)$")
    file_id: Optional[str] = None
    analysis_job_id: Optional[str] = None
    reference_value: Optional[str] = None
    notes: Optional[str] = None


class AddCaseNoteRequest(BaseModel):
    content: str = Field(..., min_length=1, max_length=5000)


@router.post("")
async def create_case(
    payload: CreateCaseRequest,
    user: AuthenticatedUser = Depends(get_current_user),
):
    supabase = get_supabase_admin()
    case_id = str(uuid.uuid4())
    case_number = f"CASE-{case_id[:8].upper()}"

    record = {
        "id": case_id,
        "user_id": user.id,
        "case_number": case_number,
        "title": payload.title,
        "description": payload.description,
        "status": "New",
        "tags": payload.tags,
    }
    resp = supabase.table("investigation_cases").insert(record).execute()
    return {"case": resp.data[0] if resp.data else record}


@router.get("")
async def list_cases(
    status_filter: Optional[str] = Query(default=None),
    user: AuthenticatedUser = Depends(get_current_user),
):
    supabase = get_supabase_admin()
    query = (
        supabase.table("investigation_cases")
        .select("*")
        .eq("user_id", user.id)
        .order("created_at", desc=True)
    )
    if status_filter:
        query = query.eq("status", status_filter)
    resp = query.execute()
    return {"cases": resp.data or []}


@router.patch("/{case_id}")
async def update_case_status(
    case_id: str,
    payload: UpdateCaseStatusRequest,
    user: AuthenticatedUser = Depends(get_current_user),
):
    supabase = get_supabase_admin()
    resp = (
        supabase.table("investigation_cases")
        .update({"status": payload.status})
        .eq("id", case_id)
        .eq("user_id", user.id)
        .execute()
    )
    if not resp.data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Case not found.")
    return {"case": resp.data[0]}


@router.post("/{case_id}/evidence")
async def add_case_evidence(
    case_id: str,
    payload: AddCaseEvidenceRequest,
    user: AuthenticatedUser = Depends(get_current_user),
):
    supabase = get_supabase_admin()
    record = {
        "case_id": case_id,
        "user_id": user.id,
        "evidence_type": payload.evidence_type,
        "file_id": payload.file_id,
        "analysis_job_id": payload.analysis_job_id,
        "reference_value": payload.reference_value,
        "notes": payload.notes,
    }
    resp = supabase.table("case_evidence").insert(record).execute()
    return {"evidence": resp.data[0] if resp.data else record}


@router.post("/{case_id}/notes")
async def add_case_note(
    case_id: str,
    payload: AddCaseNoteRequest,
    user: AuthenticatedUser = Depends(get_current_user),
):
    supabase = get_supabase_admin()
    resp = (
        supabase.table("investigation_notes")
        .insert({"case_id": case_id, "user_id": user.id, "content": payload.content})
        .execute()
    )
    return {"note": resp.data[0] if resp.data else None}
