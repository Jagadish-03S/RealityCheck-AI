import tempfile
import os
from PIL import Image
from app.analyzers.image.forensics import run_image_forensics


def test_run_image_forensics_on_synthetic_png():
    with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as tmp:
        img = Image.new("RGB", (128, 128), color=(64, 128, 192))
        img.save(tmp.name, format="PNG")
        tmp_path = tmp.name

    try:
        result = run_image_forensics(tmp_path)
        assert result["dimensions"]["width"] == 128
        assert result["dimensions"]["height"] == 128
        assert result["exif_data"]["present"] is False
        assert "heatmap_base64_png" in result["ela_summary"]
        assert result["noise_analysis"]["available"] is True
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
