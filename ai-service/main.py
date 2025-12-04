from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from transformers import pipeline
from keybert import KeyBERT
import logging

app = FastAPI()

# Initialize models (lazy loading or at startup)
# Using smaller models for CPU compatibility and speed
try:
    summarizer = pipeline("summarization", model="sshleifer/distilbart-cnn-12-6")
    kw_model = KeyBERT('all-MiniLM-L6-v2')
    logging.info("Models loaded successfully.")
except Exception as e:
    logging.error(f"Error loading models: {e}")
    summarizer = None
    kw_model = None

class TextRequest(BaseModel):
    text: str

@app.get("/")
def health_check():
    return {"status": "ok", "models_loaded": summarizer is not None}

@app.post("/summarize")
def summarize(request: TextRequest):
    if not summarizer:
        raise HTTPException(status_code=503, detail="Summarization model not available")
    
    # Truncate text if too long for the model (simple truncation)
    max_input_length = 1024
    text = request.text[:max_input_length * 4] # Approx char count
    
    try:
        summary = summarizer(text, max_length=130, min_length=30, do_sample=False)
        return {"summary": summary[0]['summary_text']}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/keywords")
def extract_keywords(request: TextRequest):
    if not kw_model:
        raise HTTPException(status_code=503, detail="Keyword model not available")
    
    try:
        keywords = kw_model.extract_keywords(request.text, keyphrase_ngram_range=(1, 2), stop_words='english', top_n=5)
        return {"keywords": [k[0] for k in keywords]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
