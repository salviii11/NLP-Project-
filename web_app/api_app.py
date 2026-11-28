import os
import sys
import json
from typing import Optional
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

from nlp_engine.extractor import extract_text_from_file
from nlp_engine.entity_recognizer import ResumeEntityExtractor
from nlp_engine.recommender import JobRecommender
from nlp_engine.matcher import JobMatcher

app = FastAPI(title="Intelligent Resume Analyzer API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

extractor = ResumeEntityExtractor()
recommender = JobRecommender()
matcher = JobMatcher()

@app.get("/", response_class=HTMLResponse)
async def serve_index():
    index_path = os.path.join(BASE_DIR, "web_app", "templates", "index.html")
    if os.path.exists(index_path):
        with open(index_path, "r", encoding="utf-8") as f:
            return f.read()
    return "<h1>Resume Analyzer API is Running.</h1>"

@app.post("/api/analyze")
async def analyze_resume(
    file: Optional[UploadFile] = File(None),
    text: Optional[str] = Form(None)
):
    raw_text = ""
    filename = "Pasted Text"
    
    if file and file.filename:
        filename = file.filename
        content = await file.read()
        raw_text = extract_text_from_file(content, filename=filename)
    elif text:
        raw_text = text

    if not raw_text.strip():
        return JSONResponse(status_code=400, content={"error": "No resume text or file provided."})

    parsed = extractor.parse(raw_text)
    recommendations = recommender.evaluate_all_jobs(raw_text, parsed["skills"])

    return {
        "filename": filename,
        "candidate_profile": parsed,
        "recommendations": recommendations
    }

@app.get("/api/jobs")
async def get_jobs():
    return recommender.get_all_jobs()

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("web_app.api_app:app", host="0.0.0.0", port=port)

