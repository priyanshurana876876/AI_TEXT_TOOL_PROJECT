import os
import pickle
import numpy as np

from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing.sequence import pad_sequences

MODEL_PATH = "lstm_model.h5"
TOKENIZER_PATH = "tokenizer.pkl"

MAX_LEN = 50

model = None
tokenizer = None


def load_plagiarism_model():
    global model, tokenizer

    if not os.path.exists(MODEL_PATH):
        print("[PLAGIARISM MODEL ERROR] lstm_model.h5 not found")
        return

    if not os.path.exists(TOKENIZER_PATH):
        print("[PLAGIARISM MODEL ERROR] tokenizer.pkl not found")
        return

    model = load_model(MODEL_PATH)

    with open(TOKENIZER_PATH, "rb") as f:
        tokenizer = pickle.load(f)

    print("[PLAGIARISM MODEL] Loaded successfully")
    print("[PLAGIARISM MODEL] Expected MAX_LEN:", MAX_LEN)


def predict_plagiarism(source_text, check_text):
    if model is None or tokenizer is None:
        return {
            "result": "Model Not Loaded",
            "score": 0,
            "confidence": 0,
            "error": "Model or tokenizer not loaded."
        }

    source_seq = tokenizer.texts_to_sequences([source_text])
    check_seq = tokenizer.texts_to_sequences([check_text])

    source_pad = pad_sequences(
        source_seq,
        maxlen=MAX_LEN,
        padding="post",
        truncating="post"
    )

    check_pad = pad_sequences(
        check_seq,
        maxlen=MAX_LEN,
        padding="post",
        truncating="post"
    )

    source_pad = np.array(source_pad, dtype="int32")
    check_pad = np.array(check_pad, dtype="int32")

    prediction = model.predict([source_pad, check_pad], verbose=0)[0][0]

    score = float(prediction)
    plagiarism_percent = round(score * 100, 2)
    original_percent = round((1 - score) * 100, 2)

    if score >= 0.5:
        result = "Plagiarized"
        confidence = plagiarism_percent
    else:
        result = "Not Plagiarized"
        confidence = original_percent

    return {
        "result": result,
        "score": plagiarism_percent,
        "original_percent": original_percent,
        "plagiarism_percent": plagiarism_percent,
        "confidence": confidence,
        "error": None
    }