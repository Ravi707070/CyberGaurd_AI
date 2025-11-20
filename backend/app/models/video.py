# app/models/video.py
from typing import Tuple, List
import os
import io
import tempfile
import cv2
import torch
from PIL import Image
from transformers import AutoProcessor, AutoModelForImageClassification


def _sample_indices(n: int, k: int) -> List[int]:
    if n <= 0:
        return []
    step = max(1, n // max(1, k))
    return list(range(0, n, step))[:k]


class DeepfakeVideoDetector:

    DEEPFAKE_THRESHOLD = 0.65

    def __init__(self, model_name: str = "prithivMLmods/deepfake-detector-model-v1"):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"

        # Load primary → fallback safely
        try:
            print("🔧 Loading primary deepfake model:", model_name)
            self.processor = AutoProcessor.from_pretrained(model_name)
            self.model = AutoModelForImageClassification.from_pretrained(
                model_name,
                torch_dtype=torch.float32
            ).to(self.device)
        except Exception:
            print("⚠ Primary failed → loading fallback model Wvolf/ViT_Deepfake_Detection")
            fallback = "Wvolf/ViT_Deepfake_Detection"
            self.processor = AutoProcessor.from_pretrained(fallback)
            self.model = AutoModelForImageClassification.from_pretrained(
                fallback,
                torch_dtype=torch.float32
            ).to(self.device)

        # Normalize labels
        raw_map = getattr(self.model.config, "id2label", {})
        self.id2label = {
            int(k): v.lower().strip()
            for k, v in raw_map.items()
            if str(k).isdigit()
        }

        # Pre-calc fake identifiers
        self.fake_keywords = [
            "fake", "deepfake", "manip", "forge", "spoof",
            "edited", "synthetic", "ai-generated",
            "non-real", "swap", "altered", "tampered"
        ]

    # -----------------------------------------
    # Frame-level prediction with robust mapping
    # -----------------------------------------
    def _predict_frame(self, img: Image.Image) -> float:
        inputs = self.processor(images=img, return_tensors="pt").to(self.device)

        with torch.no_grad():
            logits = self.model(**inputs).logits[0]
            probs = torch.softmax(logits, dim=-1)

        # Try to detect fake label
        fake_idx = None

        for idx, label in self.id2label.items():
            if any(kw in label for kw in self.fake_keywords):
                fake_idx = idx
                break

        # No explicit fake label → assume last class is FAKE
        if fake_idx is None:
            if probs.shape[0] == 1:
                fake_idx = 0
            else:
                fake_idx = probs.shape[0] - 1  # last class = fake

        fake_score = float(probs[fake_idx].item())
        return fake_score

    # -----------------------------------------
    # Main: image or video
    # -----------------------------------------
    def analyze_video_bytes(self, content: bytes, max_frames: int = 24) -> Tuple[str, float]:
        scores = []
        temp_path = None

        # Try video first
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix=".mp4") as tmp:
                tmp.write(content)
                temp_path = tmp.name

            cap = cv2.VideoCapture(temp_path)

            if cap.isOpened():
                total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

                if total_frames > 0:
                    indices = _sample_indices(total_frames, max_frames)

                    for idx in indices:
                        cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
                        ret, frame = cap.read()
                        if not ret:
                            continue

                        img = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
                        score = self._predict_frame(img)
                        scores.append(score)

            cap.release()

        finally:
            if temp_path and os.path.exists(temp_path):
                os.remove(temp_path)

        # If video processed
        if scores:
            avg_score = float(sum(scores) / len(scores))
            label = "deepfake_detected" if avg_score >= self.DEEPFAKE_THRESHOLD else "safe"
            return label, avg_score

        # Fallback → treat as image
        try:
            img = Image.open(io.BytesIO(content)).convert("RGB")
            score = self._predict_frame(img)
            label = "deepfake_detected" if score >= self.DEEPFAKE_THRESHOLD else "safe"
            return label, score
        except:
            return "safe", 0.0
