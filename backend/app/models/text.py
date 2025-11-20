# app/models/text.py
from typing import Tuple
import torch
from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification,
    TextClassificationPipeline
)


class ToxicTextClassifier:
    """
    A more stable and accurate toxicity classifier with:
    - Robust normalization for inconsistent HuggingFace outputs
    - Lower false positives
    - Strong control over thresholds
    """

    # Toxic categories we treat as harmful
    TOXIC_LABELS = {
        "toxic",
        "toxicity",
        "insult",
        "obscene",
        "threat",
        "severe_toxicity",
        "identity_hate",
        "hate",
        "abusive",
        "hate_speech"
    }

    def __init__(self, model_name: str = "unitary/toxic-bert", threshold: float = 0.60):
        self.model_name = model_name
        self.threshold = threshold

        # Load tokenizer + model
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForSequenceClassification.from_pretrained(
            model_name,
            low_cpu_mem_usage=False,
            torch_dtype=torch.float32
        )

        # Run pipeline on GPU if available
        device_id = 0 if torch.cuda.is_available() else -1

        self.pipeline = TextClassificationPipeline(
            model=self.model,
            tokenizer=self.tokenizer,
            framework="pt",
            device=device_id,
            top_k=None  # returns all label scores
        )

    # -------------------------------------------------------
    # CLEAN LABEL (normalizes HF label names)
    # -------------------------------------------------------
    def _clean_label(self, label: str) -> str:
        return label.lower().replace("_", "").replace(" ", "").strip()

    # -------------------------------------------------------
    # MAIN CLASSIFICATION METHOD
    # -------------------------------------------------------
    def classify(self, text: str) -> Tuple[str, float]:

        # Pipeline returns:
        #  [{label:..., score:...}]  OR
        #  [[{label:..., score:...}]]
        results = self.pipeline(text)

        if isinstance(results, list) and results and isinstance(results[0], list):
            results = results[0]   # unwrap nested list

        # Normalize labels
        label_scores = {}
        for r in results:
            raw_label = r["label"]
            cleaned = self._clean_label(raw_label)
            label_scores[cleaned] = float(r["score"])

        if not label_scores:
            return "safe", 0.0

        # Toxic category scores
        toxic_candidates = [
            score for label, score in label_scores.items()
            if label in self.TOXIC_LABELS
        ]

        # Final toxic score
        toxic_score = (
            max(toxic_candidates)
            if toxic_candidates
            else max(label_scores.values())  # fallback to highest label
        )

        # Toxic / safe decision
        final_label = "toxic" if toxic_score >= self.threshold else "safe"
        return final_label, float(toxic_score)
