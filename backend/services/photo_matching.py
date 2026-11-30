"""Visual similarity using OpenCV (color histogram + ORB keypoint matching).

The engine is intentionally pluggable: `PhotoMatcher` defines the interface so a
future embedding model (CLIP, DINOv2, etc.) can be dropped in without changing
the route or schema.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Protocol

import numpy as np
from PIL import Image

try:
    import cv2  # type: ignore
    _CV2_AVAILABLE = True
except Exception:  # pragma: no cover
    _CV2_AVAILABLE = False

from backend.schemas.matching import PhotoMatchResponse


class PhotoMatcher(Protocol):
    def compare(self, a: Image.Image, b: Image.Image) -> PhotoMatchResponse: ...


def _to_cv(img: Image.Image, size: int = 512) -> "np.ndarray":
    img = img.convert("RGB").resize((size, size))
    return cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)


@dataclass
class OpenCVMatcher:
    """Baseline matcher. Interchangeable with a stronger embedding model later."""

    method: str = "cv_histogram_orb_v1"

    def compare(self, a: Image.Image, b: Image.Image) -> PhotoMatchResponse:
        limitations = [
            "Visual similarity is not proof of ownership.",
            "Lighting, angle, and background differences reduce accuracy.",
            "This baseline matcher does not perform object or face recognition.",
        ]
        if not _CV2_AVAILABLE:
            return PhotoMatchResponse(
                similarity=0.0,
                confidence="low",
                components={},
                reasons=["OpenCV is not installed on the server."],
                limitations=limitations + ["Install opencv-python to enable photo matching."],
                method="unavailable",
            )

        a_cv = _to_cv(a)
        b_cv = _to_cv(b)

        # 1. Colour histogram similarity
        hist_score = self._histogram(a_cv, b_cv)
        # 2. ORB keypoint match quality (if any features)
        orb_score = self._orb(a_cv, b_cv)
        # 3. Mean colour distance proxy
        mean_score = self._mean_color(a_cv, b_cv)

        components = {
            "histogram": round(hist_score, 4),
            "orb_keypoints": round(orb_score, 4),
            "mean_color": round(mean_score, 4),
        }
        similarity = round(
            min(max(0.45 * hist_score + 0.35 * orb_score + 0.20 * mean_score, 0.0), 1.0),
            4,
        )
        confidence = "high" if similarity >= 0.7 else "medium" if similarity >= 0.4 else "low"

        reasons: List[str] = []
        if hist_score >= 0.7:
            reasons.append("Colour distributions are strongly aligned.")
        elif hist_score >= 0.4:
            reasons.append("Colour distributions partially overlap.")
        if orb_score >= 0.4:
            reasons.append("ORB detected shared local features.")
        elif orb_score > 0:
            reasons.append("A small number of ORB features matched.")
        if not reasons:
            reasons.append("Weak visual overlap; images likely depict different scenes or angles.")

        return PhotoMatchResponse(
            similarity=similarity,
            confidence=confidence,
            components=components,
            reasons=reasons,
            limitations=limitations,
            method=self.method,
        )

    @staticmethod
    def _histogram(a, b) -> float:
        hists = []
        for img in (a, b):
            h = cv2.calcHist([img], [0, 1, 2], None, [8, 8, 8], [0, 256] * 3)
            cv2.normalize(h, h)
            hists.append(h)
        # Correlation in [-1, 1]; clamp to [0,1]
        corr = float(cv2.compareHist(hists[0], hists[1], cv2.HISTCMP_CORREL))
        return max(0.0, min(1.0, (corr + 1) / 2)) if corr < 0 else corr

    @staticmethod
    def _orb(a, b) -> float:
        orb = cv2.ORB_create(nfeatures=500)
        kp1, d1 = orb.detectAndCompute(cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), None)
        kp2, d2 = orb.detectAndCompute(cv2.cvtColor(b, cv2.COLOR_BGR2GRAY), None)
        if d1 is None or d2 is None or len(kp1) < 8 or len(kp2) < 8:
            return 0.0
        bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
        matches = bf.match(d1, d2)
        if not matches:
            return 0.0
        good = [m for m in matches if m.distance < 64]
        denom = max(len(kp1), len(kp2))
        return min(1.0, len(good) / denom)

    @staticmethod
    def _mean_color(a, b) -> float:
        ma = a.reshape(-1, 3).mean(axis=0)
        mb = b.reshape(-1, 3).mean(axis=0)
        dist = float(np.linalg.norm(ma - mb))
        max_dist = float(np.linalg.norm(np.array([255, 255, 255])))
        return max(0.0, 1.0 - dist / max_dist)


def get_matcher() -> PhotoMatcher:
    # Swap this line to plug in a stronger model later.
    return OpenCVMatcher()