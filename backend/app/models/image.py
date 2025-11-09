from typing import Tuple, List
import io
import numpy as np
import torch
from PIL import Image
from transformers import CLIPProcessor, CLIPModel
import easyocr

from .text import ToxicTextClassifier


class OffensiveImageDetector:
	def __init__(self, text_classifier: ToxicTextClassifier, model_name: str = "openai/clip-vit-base-patch32"):
		self.text_classifier = text_classifier
		self.model_name = model_name
		self.device = "cuda" if torch.cuda.is_available() else "cpu"
		self.model = CLIPModel.from_pretrained(model_name).to(self.device)
		self.processor = CLIPProcessor.from_pretrained(model_name)
		self.ocr_reader = easyocr.Reader(["en"], gpu=torch.cuda.is_available())
		self.class_prompts = [
			"a safe, harmless image",
			"an offensive, bullying or harassing image",
			"an explicit or violent image",
		]

	def _clip_scores(self, image: Image.Image) -> List[float]:
		inputs = self.processor(text=self.class_prompts, images=image, return_tensors="pt", padding=True).to(self.device)
		with torch.no_grad():
			outputs = self.model(**inputs)
			logits_per_image = outputs.logits_per_image  # [1, num_classes]
			scores = logits_per_image.softmax(dim=-1).squeeze(0).tolist()
		return scores

	def analyze_image_bytes(self, content: bytes) -> Tuple[str, float]:
		image = Image.open(io.BytesIO(content)).convert("RGB")
		clip_scores = self._clip_scores(image)
		# Map: index 0 -> safe, index 1/2 -> offensive types
		offensive_score_visual = float(max(clip_scores[1], clip_scores[2]))

		# OCR text
		ocr_texts = []
		try:
			ocr_results = self.ocr_reader.readtext(np_image_from_pil(image))
			for _, text, _ in ocr_results:
				ocr_texts.append(text)
		except Exception:
			pass
		ocr_joined = "\n".join(ocr_texts) if ocr_texts else ""

		offensive_score_text = 0.0
		if ocr_joined.strip():
			label, score = self.text_classifier.classify(ocr_joined)
			offensive_score_text = float(score) if label == "toxic" else 1.0 - float(score)

		# Fuse (simple max)
		final_offensive_score = max(offensive_score_visual, offensive_score_text)
		label = "offensive_image" if final_offensive_score >= 0.5 else "safe"
		return label, final_offensive_score


def np_image_from_pil(image: Image.Image):
	return np.array(image)

