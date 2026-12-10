import base64
from typing import Any, Dict, List, Optional
import cv2
import numpy as np


def extract_sampled_frames(
    video_path: str,
    sample_interval_seconds: float = 1.0,
    max_frames: int = 20,
) -> Dict[str, Any]:
    """
    Sample frames at regular intervals from a video and detect faces using OpenCV Haar Cascade.
    Never relies on a single random frame.
    """
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise RuntimeError("Could not open video file for frame extraction.")

    fps = float(cap.get(cv2.CAP_PROP_FPS) or 0.0)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
    duration_seconds = (total_frames / fps) if fps > 0 else 0.0

    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )

    frame_step = max(1, int(fps * sample_interval_seconds)) if fps > 0 else 1
    sampled: List[Dict[str, Any]] = []
    faces_detected_total = 0
    prev_gray: Optional[np.ndarray] = None

    frame_idx = 0
    while len(sampled) < max_frames:
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
        ret, frame = cap.read()
        if not ret:
            break

        timestamp_sec = round(frame_idx / fps, 2) if fps > 0 else float(len(sampled))
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        temporal_delta = (
            round(float(np.mean(np.abs(gray.astype(np.float32) - prev_gray.astype(np.float32)))), 2)
            if prev_gray is not None and prev_gray.shape == gray.shape
            else 0.0
        )
        prev_gray = gray

        # Create compact keyframe thumbnail for interactive UI inspection
        thumb = cv2.resize(frame, (320, 180))
        _, thumb_buf = cv2.imencode(".jpg", thumb, [int(cv2.IMWRITE_JPEG_QUALITY), 75])
        thumb_b64 = base64.b64encode(thumb_buf.tobytes()).decode("ascii")

        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))
        face_count = int(len(faces))
        faces_detected_total += face_count

        sampled.append(
            {
                "frame_index": frame_idx,
                "timestamp_seconds": timestamp_sec,
                "faces_detected": face_count,
                "temporal_luminance_delta": temporal_delta,
                "thumbnail_base64_jpg": thumb_b64,
                "image_bgr": frame,
                "face_boxes": [
                    {"x": int(x), "y": int(y), "w": int(w), "h": int(h)}
                    for (x, y, w, h) in faces
                ],
            }
        )
        frame_idx += frame_step

    cap.release()

    return {
        "duration_seconds": round(duration_seconds, 2),
        "fps": round(fps, 2),
        "resolution": {"width": width, "height": height},
        "total_frames": total_frames,
        "frames_sampled": len(sampled),
        "faces_detected": faces_detected_total,
        "sampled_frames": sampled,
    }
