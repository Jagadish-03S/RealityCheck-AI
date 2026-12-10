import re
from typing import Any, Dict, List
import httpx
from app.core.config import get_settings


def extract_claims(text: str, max_claims: int = 5) -> List[str]:
    """Split input text into candidate factual claim sentences."""
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    claims = [s.strip() for s in sentences if len(s.strip()) >= 20]
    return claims[:max_claims]


def extract_keywords_and_entities(text: str) -> List[str]:
    """Extract capitalized multi-word or single-word entities as search keywords."""
    matches = re.findall(r"\b[A-Z][a-zA-Z0-9]+(?:\s+[A-Z][a-zA-Z0-9]+)*\b", text)
    seen = set()
    entities = []
    for m in matches:
        if m not in seen and len(m) > 2:
            seen.add(m)
            entities.append(m)
    return entities[:12]


def analyze_writing_style(text: str) -> Dict[str, Any]:
    """
    Compute basic lexical/structural statistics.
    Explicitly notes that writing style alone cannot reliably identify AI-generated text.
    """
    words = re.findall(r"\b\w+\b", text)
    sentences = [s for s in re.split(r"[.!?]+", text) if s.strip()]
    avg_sentence_len = round(len(words) / len(sentences), 2) if sentences else 0.0
    unique_ratio = round(len(set(w.lower() for w in words)) / len(words), 3) if words else 0.0

    return {
        "word_count": len(words),
        "sentence_count": len(sentences),
        "avg_sentence_length": avg_sentence_len,
        "lexical_diversity": unique_ratio,
        "limitation": "AI-generated text cannot be reliably identified from writing style or lexical statistics alone.",
    }


async def search_wikipedia_sources(query: str, limit: int = 2) -> Dict[str, Any]:
    """
    Query MediaWiki API for real reference articles. Never invents sources.
    """
    url = "https://en.wikipedia.org/w/api.php"
    params = {
        "action": "query",
        "list": "search",
        "srsearch": query,
        "format": "json",
        "srlimit": limit,
    }
    try:
        async with httpx.AsyncClient(timeout=8.0) as client:
            resp = await client.get(url, params=params)
            resp.raise_for_status()
            data = resp.json()
            results = data.get("query", {}).get("search", [])
            sources = []
            for item in results:
                title = item.get("title", "")
                snippet = re.sub(r"<[^>]+>", "", item.get("snippet", ""))
                sources.append(
                    {
                        "source_title": title,
                        "source_url": f"https://en.wikipedia.org/wiki/{title.replace(' ', '_')}",
                        "publication_date": item.get("timestamp", "")[:10],
                        "snippet": snippet,
                    }
                )
            return {"available": True, "sources": sources}
    except Exception as exc:
        return {"available": False, "error": str(exc), "sources": []}


async def verify_text_claims(text: str) -> Dict[str, Any]:
    settings = get_settings()
    claims = extract_claims(text)
    entities = extract_keywords_and_entities(text)
    style = analyze_writing_style(text)

    if not settings.text_verification_search_enabled:
        return {
            "claims": claims,
            "entities": entities,
            "style_indicators": style,
            "verification_status": "unavailable",
            "sources": [],
            "evidence_summary": "Source retrieval is disabled (TEXT_VERIFICATION_SEARCH_ENABLED=false).",
            "limitations": "Without external source retrieval, factual claims cannot be verified.",
        }

    all_sources: List[Dict[str, Any]] = []
    retrieval_failed = False

    for claim in claims:
        search_res = await search_wikipedia_sources(claim[:120], limit=2)
        if not search_res["available"]:
            retrieval_failed = True
            break
        for src in search_res["sources"]:
            all_sources.append(
                {
                    "claim_text": claim,
                    "source_title": src["source_title"],
                    "source_url": src["source_url"],
                    "publication_date": src["publication_date"],
                    "alignment": "inconclusive",
                    "snippet": src["snippet"],
                }
            )

    if retrieval_failed:
        return {
            "claims": claims,
            "entities": entities,
            "style_indicators": style,
            "verification_status": "unavailable",
            "sources": [],
            "evidence_summary": "Source retrieval could not be completed due to network or API unavailability.",
            "limitations": "Verification could not be completed without live source retrieval.",
        }

    claim_verdicts: List[Dict[str, Any]] = []
    for claim in claims:
        matching_sources = [s for s in all_sources if s["claim_text"] == claim]
        if not matching_sources:
            status_label = "Not independently verified"
        else:
            claim_terms = set(re.findall(r"\b[a-zA-Z0-9]{4,}\b", claim.lower()))
            snippet_terms = set(
                re.findall(
                    r"\b[a-zA-Z0-9]{4,}\b",
                    " ".join(s["snippet"] for s in matching_sources).lower(),
                )
            )
            overlap = len(claim_terms.intersection(snippet_terms)) / max(len(claim_terms), 1)
            status_label = (
                "Supported by retrieved evidence"
                if overlap >= 0.35
                else "Insufficient evidence"
            )
        claim_verdicts.append(
            {
                "claim": claim,
                "evidence_status": status_label,
                "source_count": len(matching_sources),
            }
        )

    return {
        "claims": claims,
        "claim_verdicts": claim_verdicts,
        "entities": entities,
        "style_indicators": style,
        "verification_status": "completed",
        "sources": all_sources,
        "evidence_summary": (
            f"Extracted {len(claims)} claim(s) and retrieved {len(all_sources)} reference source(s) "
            "for manual/analyst comparison."
        ),
        "limitations": (
            "Automated keyword retrieval surfaces related reference articles but does not "
            "constitute definitive fact-checking."
        ),
    }
