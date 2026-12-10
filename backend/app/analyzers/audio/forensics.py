from typing import Any, Dict, List
import numpy as np


def analyze_audio_features(audio_path: str) -> Dict[str, Any]:
    """
    Extract audio duration, sample rate, spectral features, energy-based VAD segments,
    and downsampled waveform points using Librosa.
    """
    try:
        import librosa  # type: ignore
    except ImportError as exc:
        raise RuntimeError(f"Librosa is not installed: {exc}") from exc

    y, sr = librosa.load(audio_path, sr=None, mono=True)
    duration_seconds = float(librosa.get_duration(y=y, sr=sr))

    rms = librosa.feature.rms(y=y)[0]
    zcr = librosa.feature.zero_crossing_rate(y=y)[0]
    spectral_centroid = librosa.feature.spectral_centroid(y=y, sr=sr)[0]
    mfccs = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)

    # Energy-based Voice Activity Detection (VAD)
    rms_threshold = float(np.mean(rms) * 0.6) if len(rms) > 0 else 0.0
    hop_length = 512
    vad_segments: List[Dict[str, float]] = []
    in_speech = False
    start_sec = 0.0

    for idx, val in enumerate(rms):
        t = float(idx * hop_length / sr)
        if val >= rms_threshold and not in_speech:
            in_speech = True
            start_sec = t
        elif val < rms_threshold and in_speech:
            in_speech = False
            if t - start_sec >= 0.15:
                vad_segments.append({"start_seconds": round(start_sec, 2), "end_seconds": round(t, 2)})

    if in_speech and duration_seconds - start_sec >= 0.15:
        vad_segments.append({"start_seconds": round(start_sec, 2), "end_seconds": round(duration_seconds, 2)})

    # Downsample waveform to ~120 points for frontend rendering
    num_points = min(120, len(y))
    waveform_points = []
    if num_points > 0:
        indices = np.linspace(0, len(y) - 1, num_points, dtype=int)
        for i in indices:
            waveform_points.append(
                {
                    "time_seconds": round(float(i / sr), 2),
                    "amplitude": round(float(y[i]), 4),
                }
            )

    # Energy-based Discontinuity Analysis (detect abrupt RMS jumps)
    discontinuities: List[Dict[str, float]] = []
    if len(rms) > 2:
        rms_diff = np.abs(np.diff(rms))
        jump_threshold = float(np.mean(rms_diff) + 3.5 * np.std(rms_diff))
        for idx, d in enumerate(rms_diff):
            if d > jump_threshold and jump_threshold > 0:
                discontinuities.append(
                    {
                        "timestamp_seconds": round(float((idx + 1) * hop_length / sr), 2),
                        "energy_delta": round(float(d), 5),
                    }
                )

    return {
        "duration_seconds": round(duration_seconds, 2),
        "sample_rate": int(sr),
        "spectral_features": {
            "mean_rms": round(float(np.mean(rms)), 5) if len(rms) else 0.0,
            "mean_zcr": round(float(np.mean(zcr)), 5) if len(zcr) else 0.0,
            "mean_spectral_centroid_hz": round(float(np.mean(spectral_centroid)), 2)
            if len(spectral_centroid)
            else 0.0,
            "mfcc_means": [round(float(m), 3) for m in np.mean(mfccs, axis=1)],
        },
        "vad_segments": vad_segments[:50],
        "discontinuities": discontinuities[:30],
        "waveform": waveform_points,
    }
