import os
import csv
from datetime import datetime


class ModerationLogger:
	def __init__(self, logs_dir: str = None, filename: str = "results.csv"):
		self.logs_dir = logs_dir or os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "logs")
		os.makedirs(self.logs_dir, exist_ok=True)
		self.filepath = os.path.join(self.logs_dir, filename)
		
		# Initialize CSV file (only create header if file doesn't exist)
		if not os.path.exists(self.filepath):
			with open(self.filepath, mode="w", newline="", encoding="utf-8") as f:
				writer = csv.writer(f)
				writer.writerow(["timestamp", "content_type", "label", "confidence", "mode", "source_url", "reasons"])

	def log_result(self, content_type: str, label: str, confidence: float, extras: dict | None = None) -> None:
		ts = datetime.utcnow().isoformat()
		extra = extras or {}
		mode = extra.get("mode")
		source_url = extra.get("source_url")
		reasons = extra.get("reasons")
		
		# Log to CSV file
		with open(self.filepath, mode="a", newline="", encoding="utf-8") as f:
			writer = csv.writer(f)
			writer.writerow([ts, content_type, label, confidence, mode, source_url, reasons])

