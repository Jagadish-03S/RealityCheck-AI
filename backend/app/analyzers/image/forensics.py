import base64
import io
from typing import Any, Dict
import cv2
import numpy as np
from PIL import Image, ImageChops, ImageEnhance, ExifTags


def extract_exif_metadata(image: Image.Image) -> Dict[str, Any]:
    """Extract readable EXIF metadata. Absence of EXIF does not prove manipulation."""
    exif_dict: Dict[str, Any] = {}
    raw_exif = image.getexif()
    if not raw_exif:
        return {
            "present": False,
            "tags": {},
            "note": "No EXIF metadata found. Many platforms (e.g., social media, messaging apps) strip EXIF automatically; absence does not prove manipulation.",
        }

    for tag_id, value in raw_exif.items():
        tag_name = ExifTags.TAGS.get(tag_id, str(tag_id))
        if isinstance(value, bytes):
            try:
                value = value.decode("utf-8", errors="replace")
            except Exception:
                value = repr(value)
        exif_dict[str(tag_name)] = str(value)[:200]

    return {
        "present": True,
        "tags": exif_dict,
        "note": "EXIF metadata can be edited or stripped; treat as supporting context only.",
    }


def compute_error_level_analysis(image: Image.Image, quality: int = 90) -> Dict[str, Any]:
    """
    Perform Error Level Analysis (ELA) as an exploratory forensic indicator.
    Re-saves the image at a fixed JPEG quality and measures pixel-level differences.
    """
    rgb_image = image.convert("RGB")
    buffer = io.BytesIO()
    rgb_image.save(buffer, format="JPEG", quality=quality)
    buffer.seek(0)
    resaved = Image.open(buffer).convert("RGB")

    diff = ImageChops.difference(rgb_image, resaved)
    diff_np = np.asarray(diff, dtype=np.float32)

    mean_error = float(np.mean(diff_np))
    max_error = float(np.max(diff_np))
    std_error = float(np.std(diff_np))

    # Enhance difference for visual heatmap
    extrema = diff.getextrema()
    max_diff = max([ex[1] for ex in extrema]) or 1
    scale = 255.0 / max_diff
    heatmap = ImageEnhance.Brightness(diff).enhance(min(scale, 15.0))

    heatmap_buf = io.BytesIO()
    heatmap.save(heatmap_buf, format="PNG")
    heatmap_b64 = base64.b64encode(heatmap_buf.getvalue()).decode("ascii")

    return {
        "quality_used": quality,
        "mean_error": round(mean_error, 4),
        "max_error": round(max_error, 4),
        "std_error": round(std_error, 4),
        "heatmap_base64_png": heatmap_b64,
        "limitation": "ELA is an exploratory indicator only. Uniformly re-compressed images, PNGs, or high-contrast edges can produce misleading ELA patterns; ELA alone does not prove manipulation.",
    }


def analyze_noise_consistency(image: Image.Image, grid_size: int = 4) -> Dict[str, Any]:
    """
    Estimate local noise variance across an N x N grid using a 3x3 Laplacian high-pass filter.
    Large variance across blocks can indicate spliced regions or heterogeneous processing.
    """
    gray = np.asarray(image.convert("L"), dtype=np.float32)
    h, w = gray.shape
    if h < grid_size * 8 or w < grid_size * 8:
        return {
            "available": False,
            "reason": "Image resolution too small for grid-based noise consistency analysis.",
        }

    # Simple 3x3 Laplacian kernel via numpy slicing
    laplacian = (
        -4 * gray[1:-1, 1:-1]
        + gray[:-2, 1:-1]
        + gray[2:, 1:-1]
        + gray[1:-1, :-2]
        + gray[1:-1, 2:]
    )

    lh, lw = laplacian.shape
    bh, bw = lh // grid_size, lw // grid_size
    block_stds = []
    for r in range(grid_size):
        for c in range(grid_size):
            block = laplacian[r * bh : (r + 1) * bh, c * bw : (c + 1) * bw]
            block_stds.append(float(np.std(block)))

    mean_std = float(np.mean(block_stds))
    std_of_stds = float(np.std(block_stds))
    cv = (std_of_stds / mean_std) if mean_std > 0 else 0.0

    return {
        "available": True,
        "grid": f"{grid_size}x{grid_size}",
        "mean_noise_std": round(mean_std, 4),
        "block_noise_std_deviation": round(std_of_stds, 4),
        "coefficient_of_variation": round(cv, 4),
        "limitation": "Natural scenes with smooth sky and textured foliage naturally exhibit varying local high-frequency energy.",
    }


def compute_perceptual_dhash(image: Image.Image, hash_size: int = 8) -> str:
    """Compute a 64-bit difference hash (dHash) for duplicate/similarity matching."""
    resized = image.convert("L").resize((hash_size + 1, hash_size), Image.Resampling.LANCZOS)
    pixels = np.asarray(resized, dtype=np.int16)
    diff = pixels[:, 1:] > pixels[:, :-1]
    bits = "".join("1" if b else "0" for b in diff.flatten())
    return f"{int(bits, 2):016x}"


def detect_copy_move_forgery(image_path: str, min_distance_px: float = 40.0) -> Dict[str, Any]:
    """
    Exploratory copy-move forgery detection using OpenCV ORB keypoints and self-matching.
    Flags clusters of similar keypoints separated by > min_distance_px.
    """
    img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
    if img is None:
        return {"available": False, "reason": "Could not read image for ORB analysis."}

    orb = cv2.ORB_create(nfeatures=1000)
    keypoints, descriptors = orb.detectAndCompute(img, None)
    if descriptors is None or len(keypoints) < 10:
        return {
            "available": True,
            "keypoints_found": len(keypoints) if keypoints else 0,
            "suspicious_matches": 0,
            "limitation": "Insufficient texture/keypoints for copy-move detection.",
        }

    bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=False)
    matches = bf.knnMatch(descriptors, descriptors, k=2)

    suspicious = []
    for pair in matches:
        if len(pair) < 2:
            continue
        m, n = pair[0], pair[1]
        # m is self-match (distance 0); inspect n (nearest non-self or second-nearest)
        if n.queryIdx == n.trainIdx:
            continue
        if n.distance < 32:
            pt1 = keypoints[n.queryIdx].pt
            pt2 = keypoints[n.trainIdx].pt
            spatial_dist = float(np.hypot(pt1[0] - pt2[0], pt1[1] - pt2[1]))
            if spatial_dist >= min_distance_px:
                suspicious.append(
                    {
                        "x1": round(pt1[0], 1),
                        "y1": round(pt1[1], 1),
                        "x2": round(pt2[0], 1),
                        "y2": round(pt2[1], 1),
                        "descriptor_distance": int(n.distance),
                    }
                )

    return {
        "available": True,
        "keypoints_found": len(keypoints),
        "suspicious_matches": len(suspicious),
        "sample_regions": suspicious[:15],
        "limitation": "Repeating natural textures (e.g., bricks, foliage, water) can trigger false-positive keypoint matches.",
    }


def run_image_forensics(image_path: str) -> Dict[str, Any]:
    """Run all non-ML forensic checks on an image file."""
    with Image.open(image_path) as img:
        dimensions = {
            "width": img.width,
            "height": img.height,
            "format": img.format,
            "mode": img.mode,
        }
        exif_data = extract_exif_metadata(img)
        ela_summary = compute_error_level_analysis(img)
        noise_analysis = analyze_noise_consistency(img)
        perceptual_hash = compute_perceptual_dhash(img)

    copy_move = detect_copy_move_forgery(image_path)

    return {
        "dimensions": dimensions,
        "perceptual_dhash": perceptual_hash,
        "exif_data": exif_data,
        "ela_summary": ela_summary,
        "noise_analysis": noise_analysis,
        "copy_move_detection": copy_move,
    }
