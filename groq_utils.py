import os
import re
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")


def get_client():
    if not GROQ_API_KEY:
        return None
    return Groq(api_key=GROQ_API_KEY)


def ask_groq(prompt):
    try:
        client = get_client()

        if client is None:
            return "Groq API key missing. Please add GROQ_API_KEY in your .env file."

        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.3,
            max_tokens=700
        )

        return response.choices[0].message.content.strip()

    except Exception as e:
        return f"Groq API Error: {str(e)}"


def humanize_text(text):
    prompt = f"""
Humanize the following AI-generated text.
Make it natural, simple, and human-written.
Do not change the original meaning.

Text:
{text}
"""
    return ask_groq(prompt)


def fix_grammar(text):
    prompt = f"""
Fix grammar, spelling, and sentence structure in the following text.
Return only the corrected version.

Text:
{text}
"""
    return ask_groq(prompt)


def summarize_text(text):
    prompt = f"""
Summarize the following text clearly and briefly.

Text:
{text}
"""
    return ask_groq(prompt)


def translate_text(text, language="Hindi"):
    prompt = f"""
Translate the following text into {language}.
Return only the translated text.

Text:
{text}
"""
    return ask_groq(prompt)


def extract_number(pattern, text, default="--"):
    match = re.search(pattern, text, re.IGNORECASE)
    if match:
        return match.group(1)
    return default


def detect_ai_with_groq(text):
    try:
        prompt = f"""
You are an AI text detector.

Analyze the text and return only this format:

AI Percent: number only
Human Percent: number only
Confidence: number only
Result: AI Generated / Human Written / Mixed
Explanation: short explanation

Text:
{text}
"""

        groq_result = ask_groq(prompt)

        ai_percent = extract_number(r"AI Percent:\s*(\d+)", groq_result, "--")
        human_percent = extract_number(r"Human Percent:\s*(\d+)", groq_result, "--")
        confidence = extract_number(r"Confidence:\s*(\d+)", groq_result, "--")
        result = extract_number(r"Result:\s*(.+)", groq_result, "Groq Used")

        if ai_percent != "--":
            ai_percent = int(ai_percent)

        if human_percent != "--":
            human_percent = int(human_percent)

        if confidence != "--":
            confidence = int(confidence)

        return {
            "result": result,
            "ai_percent": ai_percent,
            "human_percent": human_percent,
            "confidence": confidence,
            "source": "Groq",
            "explanation": "Groq analyzed the text. See fallback result below.",
            "used_groq": True,
            "groq_result": groq_result
        }

    except Exception as e:
        return {
            "result": "Groq Error",
            "ai_percent": "--",
            "human_percent": "--",
            "confidence": "--",
            "source": "Groq",
            "explanation": str(e),
            "used_groq": True,
            "groq_result": str(e)
        }