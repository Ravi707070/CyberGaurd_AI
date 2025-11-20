# app/utils/xai.py
import re
import io
from typing import Dict, Any, List
import os

from PIL import Image, ImageOps, ImageFilter
import pytesseract

try:
    # Windows default install path
    pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
except:
    pass

# Optional fallback OCR
try:
    import easyocr
    EASY_OCR = easyocr.Reader(["en"], gpu=False)
except:
    EASY_OCR = None


# ---------------------------------------------
# TOXIC KEYWORDS
# ---------------------------------------------
TOXIC_KEYWORDS = {
    "insult": [
        "stupid", "idiot", "dumb", "worthless", "loser", "shut up",
        "moron", "clown", "fool", "trash", "garbage", "pathetic",
        "coward", "jerk", "weirdo", "lame", "ugly", "nonsense",
        "piece of shit", "low iq", "noob", "crybaby", "weak"
    ],
    "abuse": [
        "fuck", "fucking", "motherfucker", "bullshit", "bitch",
        "bastard", "asshole", "dickhead", "pussy", "slut", "whore",
        "prick", "cunt", "shithead", "scumbag", "crap"
    ],
    "bullying": [
        "kill yourself", "go die", "nobody likes you", "you are trash",
        "you are fat", "failure", "you will never succeed", "no one cares",
        "get lost", "your life is a joke", "cry more", "stay mad",
        "you deserve nothing", "worthless human", "disgusting",
        "go cry", "fatty", "embarrassing", "shameful"
    ],
    "threat": [
        "i will kill you", "kill", "destroy you", "hurt you", "beat you",
        "slap you", "cut you", "punch you", "i will find you",
        "you will pay", "end your life", "ruin you", "smash you",
        "break your bones", "crush you"
    ],
    "sexual": [
        "send nudes", "fuck you", "horny", "suck", "jerk",
        "nude", "strip", "boobs", "nsfw", "lewd",
        "sex", "porn", "hardcore", "kiss me", "touch you"
    ]
}


def highlight_toxic_words(text: str) -> List[str]:
    """Return harmful words detected in text."""
    t = text.lower()
    found = set()
    for _, words in TOXIC_KEYWORDS.items():
        for w in words:
            if re.search(r"\b" + re.escape(w) + r"\b", t):
                found.add(w)
    return sorted(list(found))


# ---------------------------------------------
# TEXT EXPLANATION
# ---------------------------------------------
def explain_text_classification(text: str, text_detector) -> Dict[str, Any]:
    """Explain text toxicity using ML + keyword pattern analysis."""
    explanation = {"input": text}

    try:
        label, conf = text_detector.classify(text)
    except:
        label, conf = "unknown", 0.0

    explanation["label"] = label
    explanation["confidence"] = round(float(conf), 4)

    matches = highlight_toxic_words(text)
    explanation["highlights"] = matches

    if matches:
        explanation["model_reason"] = f"Harmful words detected: {', '.join(matches)}"
    else:
        explanation["model_reason"] = "No harmful keywords; decision from ML pattern analysis."

    return explanation


# ---------------------------------------------
# OCR FUNCTION (NEW)
# ---------------------------------------------
def extract_ocr(image_bytes: bytes) -> str:
    """Extract text from inside an image using Tesseract + fallback EasyOCR."""
    try:
        img = Image.open(io.BytesIO(image_bytes)).convert("L")
        img = ImageOps.invert(img)
        img = img.filter(ImageFilter.SHARPEN)

        text = pytesseract.image_to_string(img, lang="eng").strip()
        if text:
            print("[OCR] Tesseract text =", text)
            return text
    except Exception as e:
        print("[OCR ERROR] Tesseract:", e)

    # Fallback EasyOCR
    try:
        if EASY_OCR:
            result = EASY_OCR.readtext(image_bytes)
            combined = " ".join([x[1] for x in result]).strip()
            print("[OCR] EasyOCR text =", combined)
            return combined
    except Exception as e:
        print("[OCR ERROR] EasyOCR:", e)

    return ""


# ---------------------------------------------
# IMAGE EXPLANATION (MAIN)
# ---------------------------------------------
def explain_image_classification(image_bytes: bytes, image_detector, text_detector=None) -> Dict[str, Any]:
    """Explain harmful image content using vision + OCR + toxicity ML."""
    explanation = {
        "ocr_text": None,
        "ocr_highlights": [],
        "ocr_label": None,
        "ocr_confidence": None,
        "visual_flags": [],
        "model_reason": None
    }

    # 1. Vision model
    try:
        label, conf = image_detector.analyze_image_bytes(image_bytes)
    except:
        label, conf = "unknown", 0.0

    explanation["label"] = label
    explanation["confidence"] = round(float(conf), 4)

    # 2. OCR
    ocr_text = extract_ocr(image_bytes)
    explanation["ocr_text"] = ocr_text

    # 3. Toxic keywords
    if ocr_text:
        explanation["ocr_highlights"] = highlight_toxic_words(ocr_text)

        # 4. ML toxicity classifier
        if text_detector:
            try:
                t_label, t_conf = text_detector.classify(ocr_text)
                explanation["ocr_label"] = t_label
                explanation["ocr_confidence"] = round(float(t_conf), 4)
            except:
                explanation["ocr_label"] = None
                explanation["ocr_confidence"] = None

    # 5. Visual reason
    if label == "offensive_image":
        explanation["visual_flags"].append(
            "Model detected visual patterns suggesting NSFW/offensive content."
        )

    # 6. Final Reason (Priority)
    if explanation["ocr_highlights"]:
        explanation["model_reason"] = (
            f"OCR detected harmful text: {', '.join(explanation['ocr_highlights'])}"
        )
    elif explanation["ocr_label"] and explanation["ocr_label"] != "safe":
        explanation["model_reason"] = (
            f"OCR text flagged as {explanation['ocr_label']} by ML model."
        )
    elif explanation["visual_flags"]:
        explanation["model_reason"] = explanation["visual_flags"][0]
    else:
        explanation["model_reason"] = "Model decision based on visual patterns."

    return explanation


# ---------------------------------------------
# DEEPFAKE EXPLANATION
# ---------------------------------------------
def explain_deepfake(video_bytes: bytes, video_detector) -> Dict[str, Any]:
    try:
        label, conf = video_detector.analyze_video_bytes(video_bytes)
    except:
        label, conf = "unknown", 0.0

    expl = {
        "label": label,
        "confidence": round(float(conf), 4)
    }

    if label == "deepfake_detected" and conf > 0.85:
        expl["model_reason"] = "High-confidence deepfake based on facial inconsistencies."
    elif label == "deepfake_detected":
        expl["model_reason"] = "Possible deepfake — mild artifacts detected."
    else:
        expl["model_reason"] = "No deepfake indicators detected."

    return expl
