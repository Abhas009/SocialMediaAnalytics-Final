# backend/app/predictor.py
import os, json, re
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-1.5-flash").strip()

class Predictor:
    def __init__(self):
        if not API_KEY:
            print("⚠️  No GEMINI_API_KEY set in environment.")
            self.model = None
            return
        try:
            genai.configure(api_key=API_KEY)
            # Use a *current* model name; both of these work if your key is valid:
            # "gemini-1.5-flash" or "gemini-1.5-pro"
            self.model = genai.GenerativeModel(MODEL_NAME)
            print(f"✅ Loaded Gemini model: {MODEL_NAME}")
        except Exception as e:
            print("❌ Error loading Gemini model:", e)
            self.model = None

    def _safe_parse_json(self, text: str):
        try:
            block = re.search(r"\{.*\}", text, re.S).group()
            return json.loads(block)
        except Exception:
            return None

    def predict(self, title: str, text: str):
        """
        Returns a dict:
        {
          "label": "real" | "fake" | "unknown" | "error",
          "confidence": float 0..1,
          "rationale": "..."
        }
        """
        if not self.model:
            return {
                "label": "error",
                "confidence": 0.0,
                "rationale": "Gemini model unavailable (no API key or init failed)."
            }

        prompt = f"""
You are a fact-checking assistant. Given the news article below, assess whether it
sounds credible. Respond ONLY as compact JSON:

{{
  "label": "real" | "fake" | "unknown",
  "confidence": 0.0_to_1.0,
  "rationale": "one short sentence"
}}

Title: {title}
Content: {text}
"""

        try:
            resp = self.model.generate_content(prompt)
            raw = (resp.text or "").strip()
            parsed = self._safe_parse_json(raw)

            if not parsed or "label" not in parsed:
                # fallback
                guess = "real" if "true" in raw.lower() else "fake" if "false" in raw.lower() else "unknown"
                return {
                    "label": guess,
                    "confidence": float(parsed.get("confidence", 0.5)) if parsed else 0.5,
                    "rationale": raw[:400] or "No rationale."
                }

            # normalize
            label = str(parsed.get("label", "unknown")).lower()
            if label not in {"real", "fake", "unknown"}:
                label = "unknown"
            conf = parsed.get("confidence", 0.0)
            try:
                conf = float(conf)
            except Exception:
                conf = 0.0

            return {
                "label": label,
                "confidence": conf,
                "rationale": parsed.get("rationale", "No rationale.")
            }

        except Exception as e:
            return {
                "label": "error",
                "confidence": 0.0,
                "rationale": f"LLM error: {e}"
            }
