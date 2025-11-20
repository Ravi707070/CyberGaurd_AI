# app/models/image.py
from typing import Tuple, List
import io
import numpy as np
import torch
from PIL import Image
from transformers import CLIPProcessor, CLIPModel
import easyocr

from .text import ToxicTextClassifier


class OffensiveImageDetector:
    # Tunable thresholds
    VISUAL_THRESHOLD = 0.75
    TEXT_THRESHOLD = 0.60
    VISUAL_WEIGHT = 0.60
    TEXT_WEIGHT = 0.90

    # Any label indicating offensive content
    OFFENSIVE_LABELS = [
        "toxic", "offensive", "abusive",
        "harassment", "insult", "hate",
        "sexist", "threat"
    ]

    def __init__(self, text_classifier: ToxicTextClassifier,
                 model_name: str = "openai/clip-vit-base-patch32"):

        self.text_classifier = text_classifier
        self.model_name = model_name
        self.device = "cuda" if torch.cuda.is_available() else "cpu"

        # Load CLIP
        self.model = CLIPModel.from_pretrained(
            model_name,
            low_cpu_mem_usage=False,
            torch_dtype=torch.float32
        ).to(self.device)

        self.processor = CLIPProcessor.from_pretrained(model_name)

        # OCR engine
        self.ocr_reader = easyocr.Reader(["en"], gpu=torch.cuda.is_available())

        # Improved prompts for accurate scoring
        self.class_prompts = [
            "a harmless, normal, safe image",
            "an image containing offensive, abusive, hateful, or insulting content",
            "an explicit, violent, or unsafe image"
        ]

    # -------------------------------------------------
    # CLIP scoring → returns [safe, offensive, explicit]
    # -------------------------------------------------
    def _clip_scores(self, image: Image.Image) -> List[float]:
        inputs = self.processor(
            text=self.class_prompts,
            images=image,
            return_tensors="pt",
            padding=True
        )
        inputs = {k: v.to(self.device) for k, v in inputs.items()}

        with torch.no_grad():
            outputs = self.model(**inputs)
            scores = outputs.logits_per_image.softmax(dim=-1).squeeze(0).cpu().tolist()

        return scores

    # -------------------------------------------------
    # MAIN ANALYSIS
    # -------------------------------------------------
    def analyze_image_bytes(self, content: bytes) -> Tuple[str, float]:

        image = Image.open(io.BytesIO(content)).convert("RGB")

        # ------------------------------
        # 1️⃣ VISUAL OFFENSE SCORE (CLIP)
        # ------------------------------
        try:
            clip_scores = self._clip_scores(image)

            if len(clip_scores) >= 3:
                offensive_score_visual = float(max(clip_scores[1], clip_scores[2]))
            else:
                offensive_score_visual = float(clip_scores[-1])
        except:
            offensive_score_visual = 0.0

        # ------------------------------
        # 2️⃣ OCR TEXT EXTRACTION
        # ------------------------------
        ocr_texts = []
        try:
            raw_ocr = self.ocr_reader.readtext(np.array(image))
            for _, text, _ in raw_ocr:
                if text and isinstance(text, str) and text.strip():
                    ocr_texts.append(text.strip())
        except:
            raw_ocr = []

        # ------------------------------
        # 3️⃣ TEXT TOXICITY
        # ------------------------------
        offensive_score_text = 0.0
        ocr_has_toxicity = False

        if ocr_texts:
            joined = "\n".join(ocr_texts)
            label, score = self.text_classifier.classify(joined)

            # NEW: accept many labels as toxic, not only "toxic"
            if label.lower() in self.OFFENSIVE_LABELS:
                offensive_score_text = float(score)
                ocr_has_toxicity = True

        # ----------------------------------------------------
        # 4️⃣ IMPROVED RULE — DO NOT AUTO-SAFE IF TEXT EXISTS
        # ----------------------------------------------------
        # Only auto-safe if NO TEXT extracted
        if not ocr_texts and offensive_score_visual < 0.60:
            return "safe", float(offensive_score_visual)

        # ----------------------------------------------------
        # 5️⃣ FUSION LOGIC (visual + text)
        # ----------------------------------------------------
        final_score = 0.0

        # strong visual offense
        if offensive_score_visual >= self.VISUAL_THRESHOLD:
            final_score = offensive_score_visual * self.VISUAL_WEIGHT

        # strong textual toxic content
        if offensive_score_text >= self.TEXT_THRESHOLD:
            final_score = max(final_score,
                              offensive_score_text * self.TEXT_WEIGHT)

        # medium case — combine both
        if final_score == 0.0:
            final_score = (
                offensive_score_visual * self.VISUAL_WEIGHT +
                offensive_score_text * self.TEXT_WEIGHT
            ) / (self.VISUAL_WEIGHT + self.TEXT_WEIGHT)

        label = "offensive_image" if final_score >= 0.50 else "safe"
        return label, float(final_score)