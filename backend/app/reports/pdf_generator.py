import io
from typing import Any, Dict, Optional
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas


def generate_forensic_pdf(
    report_number: str,
    job: Dict[str, Any],
    file_info: Optional[Dict[str, Any]],
    details: Optional[Dict[str, Any]],
) -> bytes:
    """Generate a structured PDF forensic report using ReportLab."""
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    y = height - 50

    def draw_line(text: str, font: str = "Helvetica", size: int = 10, gap: int = 16):
        nonlocal y
        if y < 60:
            c.showPage()
            y = height - 50
        c.setFont(font, size)
        c.drawString(50, y, text[:95])
        y -= gap

    draw_line("RealityCheck AI - Digital Media Forensic Report", "Helvetica-Bold", 15, 24)
    draw_line(f"Report ID: {report_number}", "Helvetica-Bold", 10, 16)
    draw_line(f"Analysis Job ID: {job.get('id', 'N/A')}", "Helvetica", 10, 16)
    draw_line(f"Analysis Type: {str(job.get('analysis_type', 'N/A')).upper()}", "Helvetica", 10, 16)
    draw_line(f"Date: {job.get('created_at', 'N/A')}", "Helvetica", 10, 20)

    if file_info:
        draw_line("File Information", "Helvetica-Bold", 12, 18)
        draw_line(f"Filename: {file_info.get('original_filename', 'N/A')}", "Helvetica", 10, 15)
        draw_line(f"MIME Type: {file_info.get('mime_type', 'N/A')}", "Helvetica", 10, 15)
        draw_line(f"SHA-256: {file_info.get('sha256_hash', 'N/A')}", "Helvetica", 9, 20)

    draw_line("Assessment Summary", "Helvetica-Bold", 12, 18)
    draw_line(f"Overall Assessment: {job.get('overall_assessment', 'Inconclusive')}", "Helvetica", 10, 15)
    draw_line(f"Uncertainty Level: {job.get('uncertainty_level', 'high')}", "Helvetica", 10, 15)
    draw_line(f"Processing Time: {job.get('processing_time_ms', 0)} ms", "Helvetica", 10, 20)

    if details:
        draw_line("Model & Technical Details", "Helvetica-Bold", 12, 18)
        if details.get("model_name"):
            draw_line(f"Model: {details.get('model_name')}", "Helvetica", 10, 15)
        if details.get("limitations"):
            draw_line(f"Limitations: {str(details.get('limitations'))[:90]}", "Helvetica", 9, 20)

    draw_line("Forensic Disclaimer", "Helvetica-Bold", 11, 16)
    draw_line(
        "Automated AI analysis provides supporting indicators only and is NOT definitive forensic proof.",
        "Helvetica-Oblique",
        9,
        14,
    )

    c.save()
    buffer.seek(0)
    return buffer.getvalue()
