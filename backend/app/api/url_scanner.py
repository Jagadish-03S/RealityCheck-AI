import ipaddress
import socket
import ssl
from urllib.parse import urlparse
import httpx
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from app.core.security import AuthenticatedUser, get_current_user
from app.database.supabase_client import get_supabase_admin

router = APIRouter(prefix="/api/url", tags=["URL Security Analyzer"])


class UrlScanRequest(BaseModel):
    url: str


def _validate_public_url(raw_url: str) -> tuple[str, str]:
    parsed = urlparse(raw_url.strip())
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only valid http/https URLs are supported.",
        )

    hostname = parsed.hostname.lower()
    if hostname in ("localhost", "127.0.0.1", "::1"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Localhost destinations are blocked for SSRF protection.",
        )

    try:
        resolved_ip = socket.gethostbyname(hostname)
        ip_obj = ipaddress.ip_address(resolved_ip)
        if ip_obj.is_private or ip_obj.is_loopback or ip_obj.is_link_local or ip_obj.is_reserved:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Private or reserved network destinations are blocked.",
            )
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Could not resolve hostname: {exc}",
        ) from exc

    return raw_url.strip(), hostname


@router.post("/scan")
async def scan_url(
    payload: UrlScanRequest,
    user: AuthenticatedUser = Depends(get_current_user),
):
    target_url, hostname = _validate_public_url(payload.url)
    risk_indicators = []

    if hostname.startswith("xn--") or "xn--" in hostname:
        risk_indicators.append("Punycode/IDN domain detected (possible lookalike domain).")
    if hostname.count("-") >= 3:
        risk_indicators.append("Excessive hyphens in domain name.")
    if len(target_url) > 120:
        risk_indicators.append("Unusually long URL.")

    tls_info = {"available": False}
    if target_url.startswith("https://"):
        try:
            ctx = ssl.create_default_context()
            with ctx.wrap_socket(socket.socket(), server_hostname=hostname) as s:
                s.settimeout(4.0)
                s.connect((hostname, 443))
                cert = s.getpeercert()
                tls_info = {
                    "available": True,
                    "subject": dict(x[0] for x in cert.get("subject", [])),
                    "issuer": dict(x[0] for x in cert.get("issuer", [])),
                    "notAfter": cert.get("notAfter"),
                }
        except Exception as exc:
            tls_info = {"available": False, "error": str(exc)}
            risk_indicators.append("TLS certificate inspection failed.")

    redirect_chain = []
    try:
        async with httpx.AsyncClient(timeout=5.0, follow_redirects=True, max_redirects=5) as client:
            resp = await client.head(target_url)
            for r in resp.history:
                redirect_chain.append({"status": r.status_code, "url": str(r.url)})
            redirect_chain.append({"status": resp.status_code, "url": str(resp.url)})
    except Exception as exc:
        risk_indicators.append(f"Network fetch failed: {exc}")

    supabase = get_supabase_admin()
    supabase.table("threat_intelligence_records").insert(
        {
            "user_id": user.id,
            "target_url": target_url,
            "domain": hostname,
            "risk_indicators": risk_indicators,
            "tls_info": tls_info,
            "redirect_chain": redirect_chain,
        }
    ).execute()

    return {
        "target_url": target_url,
        "domain": hostname,
        "risk_indicators": risk_indicators,
        "tls_info": tls_info,
        "redirect_chain": redirect_chain,
    }
