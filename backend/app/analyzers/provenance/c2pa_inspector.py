import json
from typing import Any, Dict


def inspect_c2pa_provenance(file_path: str) -> Dict[str, Any]:
    """
    Inspect C2PA Content Credentials using c2pa-python if installed.
    Returns one of three states:
      - 'Verified provenance'
      - 'Invalid or unverifiable provenance'
      - 'No provenance information found'
    Missing provenance is never treated as evidence of manipulation.
    """
    try:
        import c2pa  # type: ignore
    except ImportError:
        return {
            "provenance_state": "No provenance information found",
            "c2pa_library_available": False,
            "creator_info": {},
            "editing_history": [],
            "manifest_summary": {},
            "note": (
                "c2pa-python is not installed in this environment. Missing or unavailable "
                "provenance is NOT evidence of manipulation."
            ),
        }

    try:
        reader = c2pa.Reader.from_file(file_path)
        manifest_json = json.loads(reader.json())
        active_id = manifest_json.get("active_manifest")
        manifests = manifest_json.get("manifests", {})
        active_manifest = manifests.get(active_id, {}) if active_id else {}

        validation_status = manifest_json.get("validation_status", [])
        has_errors = any(
            "error" in str(v.get("code", "")).lower() or "invalid" in str(v.get("explanation", "")).lower()
            for v in validation_status
        )

        state = "Invalid or unverifiable provenance" if has_errors else "Verified provenance"
        return {
            "provenance_state": state,
            "c2pa_library_available": True,
            "creator_info": {
                "claim_generator": active_manifest.get("claim_generator"),
                "title": active_manifest.get("title"),
                "signature_info": active_manifest.get("signature_info", {}),
            },
            "editing_history": active_manifest.get("assertions", []),
            "manifest_summary": {
                "active_manifest": active_id,
                "validation_status": validation_status,
            },
            "note": "C2PA Content Credentials inspected.",
        }
    except Exception:
        return {
            "provenance_state": "No provenance information found",
            "c2pa_library_available": True,
            "creator_info": {},
            "editing_history": [],
            "manifest_summary": {},
            "note": "No C2PA Content Credentials manifest found in this file. Absence of provenance does not prove manipulation.",
        }
