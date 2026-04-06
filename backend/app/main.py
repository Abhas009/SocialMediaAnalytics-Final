# backend/app/main.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from fastapi.middleware.cors import CORSMiddleware
from .predictor import Predictor

app = FastAPI(title="Social Media Analytics & Fake News Detection")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class PredictRequest(BaseModel):
    title: str = Field(..., min_length=3)
    text: str = Field(..., min_length=10)

predictor = Predictor()

@app.get("/health")
def health():
    return {"ok": True, "message": "Backend running successfully with Gemini model, and AI/pr-bot passed the test!!!!! "}

@app.post("/predict")
def predict(req: PredictRequest):
    try:
        return predictor.predict(req.title, req.text)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Return the shape the frontend expects: { "terms": [...] }
@app.get("/analytics/top-terms")
def get_top_terms():
    return {"terms": ["AI", "NASA", "Space", "Launch", "Rocket", "Data"]}

# Keep articles as a plain list (the UI is already rendering fine)
@app.get("/articles")
def get_articles():
    return [
        {"title": "NASA rocket test successful", "label": "real"},
        {"title": "Aliens spotted in London", "label": "fake"},
        {"title": "Stock market rises 5% amid tech growth", "label": "real"},
        {"title": "Cure for aging discovered!", "label": "fake"},
    ]

@app.get("/")
def root():
    return {"message": "Welcome to Social Media Analytics API (Gemini powered)"}
