from typing import Tuple
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification, TextClassificationPipeline


class ToxicTextClassifier:
	def __init__(self, model_name: str = "unitary/toxic-bert", threshold: float = 0.5):
		self.model_name = model_name
		self.threshold = threshold
		self.tokenizer = AutoTokenizer.from_pretrained(model_name)
		self.model = AutoModelForSequenceClassification.from_pretrained(model_name)
		self.pipeline = TextClassificationPipeline(
			model=self.model,
			tokenizer=self.tokenizer,
			framework="pt",
			device=0 if torch.cuda.is_available() else -1,
			return_all_scores=True,
		)

	def classify(self, text: str) -> Tuple[str, float]:
		results = self.pipeline(text)[0]
		# Some models return multiple labels; we map "toxic" class or highest toxic-like class
		label_scores = {r["label"].lower(): float(r["score"]) for r in results}
		toxic_score = label_scores.get("toxic") or max(label_scores.values())
		label = "toxic" if toxic_score >= self.threshold else "safe"
		return label, toxic_score

