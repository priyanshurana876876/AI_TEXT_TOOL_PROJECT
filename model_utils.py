import os
import joblib
import numpy as np
from groq_utils import detect_ai_with_groq

MODEL_PATH = "ai_detector_model.pkl"
VECTORIZER_PATH = "tfidf_vectorizer.pkl"

model = None
vectorizer = None


def load_ai_detector():
    global model, vectorizer

    if not os.path.exists(MODEL_PATH):
        print("[MODEL] ai_detector_model.pkl not found.")
        return

    if not os.path.exists(VECTORIZER_PATH):
        print("[MODEL] tfidf_vectorizer.pkl not found.")
        return

    model = joblib.load(MODEL_PATH)
    vectorizer = joblib.load(VECTORIZER_PATH)

    print("[MODEL] AI detector model loaded successfully.")


def predict_ai_text(text):
    try:
        result = model.predict([text])[0]

        if result == 1 or result == "AI Generated":
            return {
                "result": "AI Generated",
                "ai_percent": 85,
                "human_percent": 15,
                "confidence": 85,
                "source": "Local Model",
                "explanation": "The local model classified this text as AI generated.",
                "used_groq": False,
                "groq_result": None
            }

        elif result == 0 or result == "Human Written":
            return {
                "result": "Human Written",
                "ai_percent": 20,
                "human_percent": 80,
                "confidence": 80,
                "source": "Local Model",
                "explanation": "The local model classified this text as human written.",
                "used_groq": False,
                "groq_result": None
            }

        else:
            return detect_ai_with_groq(text)

    except Exception as e:
        print("Local model error:", e)
        return detect_ai_with_groq(text)