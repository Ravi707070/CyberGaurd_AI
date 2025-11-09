import io
import os
import base64
import time
from typing import Optional, List, Dict, Any

from fastapi import FastAPI, UploadFile, File, Form, Header, HTTPException, Depends, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel
from dotenv import load_dotenv
from starlette.middleware.base import BaseHTTPMiddleware

from .utils.auth import verify_api_key
from .utils.logging_utils import ModerationLogger
from .utils.metrics import (
	record_request, record_blocked, record_inference_time, 
	update_last_moderation, get_metrics
)
from .models.text import ToxicTextClassifier
from .models.image import OffensiveImageDetector
from .models.video import DeepfakeVideoDetector


load_dotenv()

API_KEY_ENV = os.getenv("API_KEY", "")
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "*")

app = FastAPI(title="CyberGuard AI – Multi-Modal Content Moderation")

app.add_middleware(
	CORSMiddleware,
	allow_origins=[ALLOWED_ORIGINS] if ALLOWED_ORIGINS != "*" else ["*"],
	allow_credentials=True,
	allow_methods=["*"],
	allow_headers=["*"],
)


# Metrics middleware
class MetricsMiddleware(BaseHTTPMiddleware):
	async def dispatch(self, request: Request, call_next):
		if request.url.path.startswith("/api/"):
			record_request(request.url.path, request.method)
		response = await call_next(request)
		return response

app.add_middleware(MetricsMiddleware)




class AdModerationRequest(BaseModel):
	text: Optional[str] = None
	image_base64: Optional[str] = None  # base64 encoded image string (data URL or raw)
	url: Optional[str] = None
	signals: Optional[Dict[str, Any]] = None  # e.g., frame_time, element_size, domain


# Initialize models (lazy on first request)
text_classifier: Optional[ToxicTextClassifier] = None
image_detector: Optional[OffensiveImageDetector] = None
video_detector: Optional[DeepfakeVideoDetector] = None
logger = ModerationLogger()


def get_text_classifier() -> ToxicTextClassifier:
	global text_classifier
	if text_classifier is None:
		text_classifier = ToxicTextClassifier()
	return text_classifier


def get_image_detector() -> OffensiveImageDetector:
	global image_detector
	if image_detector is None:
		image_detector = OffensiveImageDetector(get_text_classifier())
	return image_detector


def get_video_detector() -> DeepfakeVideoDetector:
	global video_detector
	if video_detector is None:
		video_detector = DeepfakeVideoDetector()
	return video_detector


@app.get("/")
def root():
	return {"status": "ok", "service": "CyberGuard AI"}


@app.get("/metrics")
def metrics():
	return PlainTextResponse(get_metrics(), media_type="text/plain")


@app.post("/api/analyze/text")
def analyze_text(text: str = Form(...), x_api_key: str = Header(default="")):
	verify_api_key(x_api_key)
	start_time = time.time()
	clf = get_text_classifier()
	label, confidence = clf.classify(text)
	inference_duration = time.time() - start_time
	
	record_inference_time("text", inference_duration)
	update_last_moderation("text")
	if label in ("toxic", "offensive"):
		record_blocked("text", label)
	
	logger.log_result("text", label, confidence)
	return {"label": label, "confidence": round(float(confidence), 4)}


@app.post("/api/analyze/image")
async def analyze_image(file: UploadFile = File(...), x_api_key: str = Header(default="")):
	verify_api_key(x_api_key)
	start_time = time.time()
	detector = get_image_detector()
	image_bytes = await file.read()
	label, confidence = detector.analyze_image_bytes(image_bytes)
	inference_duration = time.time() - start_time
	
	record_inference_time("image", inference_duration)
	update_last_moderation("image")
	if label in ("offensive_image", "offensive"):
		record_blocked("image", label)
	
	logger.log_result("image", label, confidence)
	return {"label": label, "confidence": round(float(confidence), 4)}


@app.post("/api/analyze/video")
async def analyze_video(file: UploadFile = File(...), x_api_key: str = Header(default="")):
	verify_api_key(x_api_key)
	start_time = time.time()
	detect = get_video_detector()
	video_bytes = await file.read()
	label, confidence = detect.analyze_video_bytes(video_bytes)
	inference_duration = time.time() - start_time
	
	record_inference_time("video", inference_duration)
	update_last_moderation("video")
	if label == "deepfake_detected":
		record_blocked("video", label)
	
	logger.log_result("video", label, confidence)
	return {"label": label, "confidence": round(float(confidence), 4)}


@app.post("/api/moderate/ad")
def moderate_ad(payload: AdModerationRequest, x_api_key: str = Header(default=""), x_mode: str = Header(default="standard")):
	verify_api_key(x_api_key)
	start_time = time.time()
	clf = get_text_classifier()
	img = get_image_detector()

	labels: List[str] = []
	confidences: List[float] = []
	reasons: List[str] = []

	if payload.text:
		l, c = clf.classify(payload.text)
		labels.append(l)
		confidences.append(float(c))
		reasons.append("text_analysis")

	if payload.image_base64:
		try:
			data = payload.image_base64
			if "," in data:
				data = data.split(",", 1)[1]
			image_bytes = base64.b64decode(data)
			l, c = img.analyze_image_bytes(image_bytes)
			labels.append(l)
			confidences.append(float(c))
			reasons.append("image_analysis")
		except Exception as e:
			raise HTTPException(status_code=400, detail=f"Invalid image data: {e}")

	# Simple URL heuristic
	if payload.url:
		url_lc = payload.url.lower()
		if any(k in url_lc for k in ["ads", "doubleclick", "adservice", "impression", "track", "promo", "sponsor"]):
			labels.append("offensive")
			confidences.append(0.8)
			reasons.append("url_pattern")

	if not labels:
		raise HTTPException(status_code=400, detail="No content provided to analyze.")

	# Mode thresholds
	mode = (x_mode or "standard").strip().lower()
	thresholds = {"standard": 0.8, "strict": 0.6, "paranoid": 0.4}
	threshold = thresholds.get(mode, 0.8)

	# Fuse decision
	max_conf = max(confidences)
	is_offensive = any(l in ("toxic", "offensive_image", "deepfake_detected", "offensive") and c >= threshold for l, c in zip(labels, confidences))
	final_label = "offensive" if is_offensive else "safe"
	final_conf = max_conf if final_label == "offensive" else 1.0 - max_conf
	
	inference_duration = time.time() - start_time
	record_inference_time("ad", inference_duration)
	update_last_moderation("ad")
	
	if final_label == "offensive":
		record_blocked("ad", final_label)
		action = "block"
		reason = f"Detected {', '.join(set(reasons))} with confidence {final_conf:.2f}"
	else:
		action = "allow"
		reason = "Content appears safe"

	source_url = payload.url or (payload.signals.get("domain") if payload.signals and isinstance(payload.signals, dict) else None)
	logger.log_result("ad", final_label, final_conf, extras={"mode": mode, "source_url": source_url, "reasons": ",".join(reasons)})
	return {"action": action, "reason": reason, "label": final_label, "confidence": round(float(final_conf), 4)}


@app.get("/generate_key")
def generate_key(x_api_key: str = Header(default="")):
	# Simple admin gate: only allow if current key is provided
	verify_api_key(x_api_key)
	seed = os.urandom(24)
	new_key = base64.urlsafe_b64encode(seed).decode().rstrip("=")
	return {"api_key": new_key}


if __name__ == "__main__":
	import uvicorn
	uvicorn.run(app, host=os.getenv("BACKEND_HOST", "0.0.0.0"), port=int(os.getenv("BACKEND_PORT", 8000)))

