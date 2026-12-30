import base64, io, json, os, re
from dotenv import load_dotenv

load_dotenv()
KEY = os.getenv("LLM_API_KEY", "").strip()
GROQ = KEY.startswith("gsk_")
NAME = "Groq" if GROQ else "xAI Grok"
URL = "https://api.groq.com/openai/v1" if GROQ else "https://api.x.ai/v1"
TEXT = os.getenv("LLM_MODEL") or ("openai/gpt-oss-120b" if GROQ else "grok-4.6")
VISION = os.getenv("LLM_VISION_MODEL") or ("qwen/qwen3.8-27b" if GROQ else TEXT)

def client():
    from openai import OpenAI
    return OpenAI(api_key=KEY, base_url=URL)

def chat(messages, model=None, **extra):
    r = client().chat.completions.create(model=model or TEXT, messages=messages, **extra)
    return re.sub(r"<think>.*?</think>", "", r.choices[0].message.content or "", flags=re.S).strip()

SYSTEM = """You are AURA, a cautious health and agriculture assistant. Reply in {lang}, in plain words.
Separate model predictions, possible interpretations, and what cannot be determined.
Never state a diagnosis; a confidence score is not a disease probability.
You cannot see the image, only the JSON findings. Never invent findings, or drug or pesticide dosages.
For emergency signs, say to call 112 (India) or local emergency services now.
Model results: {context}"""

def ask(history, lang, context=None):
    if not KEY:
        return "AI is unavailable: add LLM_API_KEY to .env."
    system = SYSTEM.format(lang=lang, context=json.dumps(context) if context else "none")
    try:
        return chat([{"role": "system", "content": system}] + history) or "No answer was returned."
    except Exception as e:
        return f"{NAME} request failed ({type(e).__name__}). Check the key, model name and credits."
