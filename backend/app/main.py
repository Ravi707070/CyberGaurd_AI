# app/main.py  backend code ((dont change any old code))
import os
import base64
import time
from typing import Optional, Dict, Any
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, Form, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
from fastapi.responses import JSONResponse

# === Models & Auth (your existing modules) ===
from app.utils.auth import verify_api_key
from app.models.text import ToxicTextClassifier
from app.models.image import OffensiveImageDetector
from app.models.video import DeepfakeVideoDetector

# -------------------------------------------------
# ENV & APP SETUP
# -------------------------------------------------
load_dotenv(dotenv_path=Path(__file__).resolve().parent.parent / ".env")

API_KEY_ENV = os.getenv("API_KEY", "")
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "*")

app = FastAPI(title="CyberGuard AI – Multi-Modal Content Moderation (Enhanced)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if ALLOWED_ORIGINS == "*" else [ALLOWED_ORIGINS],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------------------------------------------------
# LOAD MODELS (ONCE)
# -------------------------------------------------
print("Loading ...")
TEXT_DETECTOR = ToxicTextClassifier()

print(" Loading... ")
IMAGE_DETECTOR = OffensiveImageDetector(TEXT_DETECTOR)

print(" Loading...")
VIDEO_DETECTOR = DeepfakeVideoDetector()

# -------------------------------------------------
# Simple in-memory rate limit per api key (very small)
# Not meant as production-grade, just to avoid accidental abuse
# -------------------------------------------------
RATE_LIMIT = {}
RATE_LIMIT_WINDOW = 60  # seconds
RATE_LIMIT_MAX = 120    # max requests per window per api_key

def check_and_increment_rate(api_key: str):
    if not api_key:
        api_key = "anon"
    now = int(time.time())
    window_start = now - (now % RATE_LIMIT_WINDOW)
    entry = RATE_LIMIT.get(api_key)
    if not entry or entry.get("window") != window_start:
        RATE_LIMIT[api_key] = {"window": window_start, "count": 1}
        return True
    if entry["count"] >= RATE_LIMIT_MAX:
        return False
    entry["count"] += 1
    return True

# -------------------------------------------------
# Pydantic: Ad Moderation Input
# -------------------------------------------------
class AdModerationRequest(BaseModel):
    text: Optional[str] = None
    image_base64: Optional[str] = None
    url: Optional[str] = None
    signals: Optional[Dict[str, Any]] = None

# -------------------------------------------------
# ROOT & Health
# -------------------------------------------------
@app.get("/")
def root():
    return {"status": "ok", "service": "CyberGuard AI"}

@app.get("/health")
def health():
    return {"status": "ok", "time": int(time.time())}

# -------------------------------------------------
# TEXT / IMAGE / VIDEO ANALYSIS (unchanged API names kept)
# -------------------------------------------------
@app.post("/api/analyze/text")
def analyze_text(text: str = Form(...), x_api_key: str = Header(default="")):
    verify_api_key(x_api_key)
    label, confidence = TEXT_DETECTOR.classify(text)
    print(f"[TEXT] → {label} ({confidence:.3f})")
    return {"label": label, "confidence": round(float(confidence), 4)}

# ============================================================
# REAL-TIME HARM INTERVENTION AGENT (NEW)
# ============================================================

def intervention_agent(score: float):
    if score < 0.30:
        return {"action": "allow"}

    if score < 0.60:
        return {
            "action": "warn",
            "message": "Your message may sound rude. Do you want to review it?"
        }

    if score < 0.85:
        return {
            "action": "suggest_rephrase",
            "suggestions": [
                "Try expressing your point without harsh wording.",
                "Consider rewriting it in a respectful tone."
            ]
        }

    return {
        "action": "notify_admin",
        "message": "This message contains severe harmful or abusive content."
    }


@app.post("/api/agent/intervene")
def intervene_text(text: str = Form(...), x_api_key: str = Header(default="")):
    verify_api_key(x_api_key)

    label, confidence = TEXT_DETECTOR.classify(text)
    decision = intervention_agent(float(confidence))

    return {
        "label": label,
        "confidence": round(float(confidence), 4),
        "decision": decision
    }


@app.post("/api/analyze/image")
async def analyze_image(file: UploadFile = File(...), x_api_key: str = Header(default="")):
    verify_api_key(x_api_key)
    image_bytes = await file.read()
    try:
        img_label, img_conf = IMAGE_DETECTOR.analyze_image_bytes(image_bytes)
    except Exception as e:
        print(" Offensive image detection error:", e)
        img_label, img_conf = "safe", 0.0
    try:
        df_label, df_conf = VIDEO_DETECTOR.analyze_video_bytes(image_bytes)
    except Exception as e:
        print(" Deepfake detection error:", e)
        df_label, df_conf = "safe", 0.0
    print(f" [IMAGE] Offensive={img_label}({img_conf:.3f}) | Deepfake={df_label}({df_conf:.3f})")
    if df_label == "deepfake_detected":
        final_label = df_label
        final_confidence = df_conf
    else:
        final_label = img_label
        final_confidence = img_conf
    return {
        "label": final_label,
        "confidence": round(float(final_confidence), 4),
        "image": {"label": img_label, "confidence": round(float(img_conf), 4)},
        "deepfake": {"label": df_label, "confidence": round(float(df_conf), 4)}
    }

@app.post("/api/analyze/deepfake")
async def analyze_deepfake(file: UploadFile = File(...), x_api_key: str = Header(default="")):
    verify_api_key(x_api_key)
    content_bytes = await file.read()
    label, confidence = VIDEO_DETECTOR.analyze_video_bytes(content_bytes)
    print(f"[DEEPFAKE] → {label} ({confidence:.3f})")
    return {"label": label, "confidence": round(float(confidence), 4)}

@app.post("/api/analyze/video")
async def analyze_video(file: UploadFile = File(...), x_api_key: str = Header(default="")):
    verify_api_key(x_api_key)
    video_bytes = await file.read()
    label, confidence = VIDEO_DETECTOR.analyze_video_bytes(video_bytes)
    print(f"[VIDEO] → {label} ({confidence:.3f})")
    return {"label": label, "confidence": round(float(confidence), 4)}

# -------------------------------------------------
# AD MODERATION (main)
# -------------------------------------------------
@app.post("/api/moderate/ad")
def moderate_ad(payload: AdModerationRequest, x_api_key: str = Header(default="")):
    # verify + rate-limit
    verify_api_key(x_api_key)
    if not check_and_increment_rate(x_api_key):
        raise HTTPException(status_code=429, detail="Rate limit exceeded")

    labels = []
    confidences = []
    reasons = []

    # Text
    if payload.text:
        try:
            l, c = TEXT_DETECTOR.classify(payload.text)
            labels.append(l); confidences.append(float(c)); reasons.append("text_analysis")
        except Exception as e:
            print(" Text classification error:", e)

    # Image
    if payload.image_base64:
        try:
            data = payload.image_base64.split(",")[-1]
            image_bytes = base64.b64decode(data)
            l, c = IMAGE_DETECTOR.analyze_image_bytes(image_bytes)
            labels.append(l); confidences.append(float(c)); reasons.append("image_analysis")
        except Exception as e:
            print(" Image analysis error:", e)
            raise HTTPException(status_code=400, detail="Invalid image data or processing error")

    # URL heuristic
    if payload.url:
        try:
            if any(k in payload.url.lower() for k in ["ads", "promo", "doubleclick", "track", "utm_source"]):
                labels.append("potential_ad"); confidences.append(0.4); reasons.append("url_pattern")
        except Exception:
            pass

    if not labels:
        raise HTTPException(status_code=400, detail="No content provided")

    # Fusion logic
    if any(l in ["toxic", "offensive_image", "deepfake_detected"] for l in labels):
        final_label = "offensive"
        action = "block"
    else:
        final_label = "safe"
        action = "allow"

    return {"action": action, "reason": ",".join(reasons), "label": final_label, "confidence": round(max(confidences), 4)}

# -------------------------------------------------
# BACKWARDS-COMPATIBILITY
# -------------------------------------------------
@app.post("/moderate/ad")
def moderate_ad_alias(request: Request, payload: AdModerationRequest, x_api_key: str = Header(default="")):
    return moderate_ad(payload, x_api_key=x_api_key)

# -------------------------------------------------
# EXCEPTION HANDLER
# -------------------------------------------------
@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    print("Unhandled exception:", exc)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})

# =================================================
# ============== EXPLAINABLE AI (NEW) =============
# =================================================

from app.utils.xai import (
    explain_text_classification,
    explain_image_classification,
    explain_deepfake,
)

# ------------------ TEXT XAI ---------------------
@app.post("/api/explain/text")
def explain_text_endpoint(text: str = Form(...), x_api_key: str = Header(default="")):
    verify_api_key(x_api_key)
    explanation = explain_text_classification(text, TEXT_DETECTOR)
    return {
        "label": explanation["label"],
        "confidence": explanation["confidence"],
        "explanation": explanation
    }

# ------------------ IMAGE XAI ---------------------
@app.post("/api/explain/image")
async def explain_image_endpoint(file: UploadFile = File(...), x_api_key: str = Header(default="")):
    verify_api_key(x_api_key)

    image_bytes = await file.read()

    img_expl = explain_image_classification(image_bytes, IMAGE_DETECTOR, TEXT_DETECTOR)
    df_expl = explain_deepfake(image_bytes, VIDEO_DETECTOR)

    # Final label: deepfake > image
    final_label = df_expl["label"] if df_expl["label"] == "deepfake_detected" else img_expl["label"]
    final_conf = df_expl["confidence"] if df_expl["label"] == "deepfake_detected" else img_expl["confidence"]

    return {
        "label": final_label,
        "confidence": final_conf,
        "image_explanation": img_expl,
        "deepfake_explanation": df_expl
    }

# ------------------ AD XAI ---------------------
@app.post("/api/explain/ad")
def explain_ad_endpoint(payload: AdModerationRequest, x_api_key: str = Header(default="")):
    verify_api_key(x_api_key)
    if not check_and_increment_rate(x_api_key):
        raise HTTPException(status_code=429, detail="Rate limit exceeded")

    parts = []
    labels = []
    confs = []

    if payload.text:
        txt_expl = explain_text_classification(payload.text, TEXT_DETECTOR)
        parts.append({"type": "text", "explanation": txt_expl})
        labels.append(txt_expl["label"])
        confs.append(txt_expl["confidence"])

    if payload.image_base64:
        data = payload.image_base64.split(",")[-1]
        image_bytes = base64.b64decode(data)
        img_expl = explain_image_classification(image_bytes, IMAGE_DETECTOR, TEXT_DETECTOR)
        parts.append({"type": "image", "explanation": img_expl})
        labels.append(img_expl["label"])
        confs.append(img_expl["confidence"])

    # fusion
    if any(l in ["toxic", "offensive_image", "deepfake_detected"] for l in labels):
        final_label = "offensive"
        action = "block"
    else:
        final_label = "safe"
        action = "allow"

    return {
        "action": action,
        "label": final_label,
        "confidence": max(confs) if confs else 0.0,
        "parts": parts
    }


# -------------------------------------------------
# RUN SERVER
# -------------------------------------------------
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=os.getenv("BACKEND_HOST", "0.0.0.0"), port=int(os.getenv("BACKEND_PORT", 8000)))
