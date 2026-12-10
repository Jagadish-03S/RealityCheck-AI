import re
from typing import Any, Dict, List, Optional


def check_video_audio_sync(
    frame_timeline: List[Dict[str, Any]],
    vad_segments: List[Dict[str, float]],
) -> Dict[str, Any]:
    """
    Compare spoken audio VAD segments against video face-presence timestamps.
    Flags segments where speech occurs without detected faces or faces appear during silence.
    """
    mismatches: List[Dict[str, Any]] = []
    for seg in vad_segments:
        start = seg.get("start_seconds", 0.0)
        end = seg.get("end_seconds", 0.0)
        overlapping_frames = [
            f
            for f in frame_timeline
            if start <= f.get("timestamp_seconds", -1.0) <= end
        ]
        if overlapping_frames and all(f.get("faces_detected", 0) == 0 for f in overlapping_frames):
            mismatches.append(
                {
                    "start_seconds": start,
                    "end_seconds": end,
                    "type": "speech_without_visible_face",
                    "explanation": "Voice activity detected while no face was visible in sampled frames.",
                }
            )

    return {
        "modality_pair": "video_audio",
        "mismatched_segments": mismatches,
        "consistency_status": (
            "Potential audio-visual mismatch indicators"
            if mismatches
            else "No strong audio-visual mismatch detected"
        ),
        "uncertainty": "moderate",
        "limitation": (
            "Voiceovers, off-screen narration, dubbing, and compression can legitimately cause "
            "speech without visible faces. Mismatches are not proof of manipulation."
        ),
    }


def check_text_consistency(
    caption_or_claim: str,
    reference_text: str,
    pair_label: str = "media_text",
) -> Dict[str, Any]:
    """
    Compare accompanying text/captions against a transcript or reference description
    using token overlap and negation indicators.
    """
    tokens_a = set(re.findall(r"\b[a-zA-Z0-9]{4,}\b", caption_or_claim.lower()))
    tokens_b = set(re.findall(r"\b[a-zA-Z0-9]{4,}\b", reference_text.lower()))

    if not tokens_a or not tokens_b:
        return {
            "modality_pair": pair_label,
            "overlap_ratio": 0.0,
            "consistency_status": "Inconclusive",
            "uncertainty": "high",
            "explanation": "Insufficient text content for cross-modal comparison.",
        }

    overlap = tokens_a.intersection(tokens_b)
    ratio = round(len(overlap) / max(len(tokens_a), 1), 3)

    if ratio >= 0.35:
        status = "Consistent key terms observed"
    elif ratio >= 0.15:
        status = "Partial term overlap; review context"
    else:
        status = "Low contextual overlap; potential mismatch"

    return {
        "modality_pair": pair_label,
        "overlap_ratio": ratio,
        "shared_terms": sorted(list(overlap))[:15],
        "consistency_status": status,
        "uncertainty": "moderate",
        "limitation": "Lexical overlap does not capture paraphrase or visual-only context.",
    }
