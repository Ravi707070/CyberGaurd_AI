from typing import Tuple
import os
import io
import tempfile
import cv2
import torch
from PIL import Image
from transformers import AutoProcessor, AutoModelForImageClassification


class DeepfakeVideoDetector:
	def __init__(self, model_name: str = "prithivMLmods/deepfake-detector-model-v1"):
		self.model_name = model_name
		self.device = "cuda" if torch.cuda.is_available() else "cpu"
		# Use generic image classifier interface
		try:
			self.processor = AutoProcessor.from_pretrained(model_name)
			self.model = AutoModelForImageClassification.from_pretrained(model_name).to(self.device)
		except Exception:
			# Fallback to alternative model if primary fails
			self.processor = AutoProcessor.from_pretrained("Wvolf/ViT_Deepfake_Detection")
			self.model = AutoModelForImageClassification.from_pretrained("Wvolf/ViT_Deepfake_Detection").to(self.device)

	def _predict_image(self, image: Image.Image) -> float:
		inputs = self.processor(images=image, return_tensors="pt").to(self.device)
		with torch.no_grad():
			outputs = self.model(**inputs)
			probs = torch.nn.functional.softmax(outputs.logits, dim=-1).squeeze(0)
		# Heuristic: choose label that looks like deepfake/manipulated if known, else max of class 1
		if hasattr(self.model.config, "id2label"):
			labels = self.model.config.id2label
			# try to find a label containing deepfake/manipulated
			for i, name in labels.items():
				if "fake" in name.lower() or "manip" in name.lower():
					return float(probs[int(i)].item())
		# fallback: assume index 1 is fake
		return float(probs[1].item()) if probs.numel() > 1 else float(probs[0].item())

	def analyze_video_bytes(self, content: bytes, max_frames: int = 24) -> Tuple[str, float]:
		# Write to temp file for cv2
		with tempfile.NamedTemporaryFile(delete=False, suffix=".mp4") as tmp:
			tmp.write(content)
			tmp_path = tmp.name
		caps = cv2.VideoCapture(tmp_path)
		if not caps.isOpened():
			os.unlink(tmp_path)
			raise ValueError("Could not read video stream")

		n_frames = int(caps.get(cv2.CAP_PROP_FRAME_COUNT)) or 0
		indices = _sample_indices(n_frames, max_frames)
		scores = []
		for idx in indices:
			caps.set(cv2.CAP_PROP_POS_FRAMES, idx)
			ret, frame = caps.read()
			if not ret:
				continue
			image = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
			score = self._predict_image(image)
			scores.append(score)

		caps.release()
		os.unlink(tmp_path)

		if not scores:
			return "safe", 0.0
		avg_score = float(sum(scores) / len(scores))
		label = "deepfake_detected" if avg_score >= 0.5 else "safe"
		return label, avg_score


def _sample_indices(n: int, k: int) -> list:
	if n <= 0:
		return []
	step = max(1, n // max(1, k))
	return list(range(0, n, step))[:k]

