from fastapi import FastAPI, UploadFile, File, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel
from typing import List, Optional
import httpx
import os
import requests
from jose import JWTError, jwt
from passlib.context import CryptContext
from datetime import datetime, timedelta

app = FastAPI()

# Configuration
MAYAN_URL = os.getenv("MAYAN_API_URL", "http://mayan:8000/api/v4/")
MAYAN_ADMIN_USER = os.getenv("MAYAN_ADMIN_USER", "admin")
MAYAN_ADMIN_PASSWORD = os.getenv("MAYAN_ADMIN_PASSWORD", "adminpass")
AI_SERVICE_URL = os.getenv("AI_SERVICE_URL", "http://ai-service:8001")

SECRET_KEY = "supersecretkey" # Change in production
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Auth
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

class User(BaseModel):
    username: str
    role: str

class Token(BaseModel):
    access_token: str
    token_type: str

# Mock Database for users
users_db = {
    "admin": {"username": "admin", "password_hash": pwd_context.hash("admin"), "role": "admin"},
    "user": {"username": "user", "password_hash": pwd_context.hash("user"), "role": "user"}
}

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

async def get_current_user(token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid credentials")
        user = users_db.get(username)
        if user is None:
            raise HTTPException(status_code=401, detail="User not found")
        return User(username=user["username"], role=user["role"])
    except JWTError:
        raise HTTPException(status_code=401, detail="Could not validate credentials")

@app.post("/token", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = users_db.get(form_data.username)
    if not user or not pwd_context.verify(form_data.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    access_token = create_access_token(data={"sub": user["username"], "role": user["role"]})
    return {"access_token": access_token, "token_type": "bearer"}

# Mayan Helper
def get_mayan_token():
    # In a real app, cache this token
    try:
        response = requests.post(f"{MAYAN_URL}auth/token/obtain/", data={"username": MAYAN_ADMIN_USER, "password": MAYAN_ADMIN_PASSWORD})
        response.raise_for_status()
        return response.json()["token"]
    except Exception as e:
        print(f"Error getting Mayan token: {e}")
        return None

@app.post("/documents/upload")
async def upload_document(file: UploadFile = File(...), current_user: User = Depends(get_current_user)):
    # 1. Upload to Mayan
    mayan_token = get_mayan_token()
    if not mayan_token:
        raise HTTPException(status_code=500, detail="Could not connect to Mayan")
    
    headers = {"Authorization": f"Token {mayan_token}"}
    
    # Create document type and document first (simplified flow)
    # Assuming a default document type exists or using ID 1
    # For simplicity in this demo, we'll try to use ID 1. In a real setup, we'd query types.
    
    files = {"file_new": (file.filename, file.file, file.content_type)}
    data = {"document_type_id": 1} 
    
    # Note: Mayan API for upload is complex. Usually:
    # 1. POST /documents/documents/ (create metadata)
    # 2. POST /documents/documents/{id}/files/ (upload file)
    # Or simplified upload view.
    
    # Let's try the simplified upload endpoint if available or standard flow
    # Standard flow:
    try:
        # Create Document
        create_res = requests.post(f"{MAYAN_URL}documents/", headers=headers, data={"document_type_id": 1, "label": file.filename, "description": "Uploaded via Coffre-Fort"})
        if create_res.status_code != 201:
             # If doc type 1 doesn't exist, we might fail here. 
             # Fallback: list doc types and pick first
             types_res = requests.get(f"{MAYAN_URL}document_types/", headers=headers)
             if types_res.status_code == 200 and types_res.json()['results']:
                 doc_type_id = types_res.json()['results'][0]['id']
                 create_res = requests.post(f"{MAYAN_URL}documents/", headers=headers, data={"document_type_id": doc_type_id, "label": file.filename})
        
        create_res.raise_for_status()
        doc_data = create_res.json()
        doc_id = doc_data['id']
        
        # Upload File
        # Reset file pointer
        await file.seek(0)
        file_content = await file.read()
        upload_res = requests.post(f"{MAYAN_URL}documents/{doc_id}/files/", headers=headers, files={"file_new": (file.filename, file_content, file.content_type)}, data={"action_name": "replace"})
        upload_res.raise_for_status()
        
        # 2. AI Processing (Async in background ideally, but sync here for demo)
        # Extract text (Mocking text extraction or waiting for Mayan OCR is tricky synchronously)
        # We will send the raw text if it's a txt file, or just a placeholder for PDF until OCR is done.
        # For this demo, let's assume we can extract some text or use a placeholder.
        
        extracted_text = "Document content placeholder. Mayan is processing OCR."
        
        # Call AI Service
        async with httpx.AsyncClient() as client:
            summary_res = await client.post(f"{AI_SERVICE_URL}/summarize", json={"text": extracted_text})
            keywords_res = await client.post(f"{AI_SERVICE_URL}/keywords", json={"text": extracted_text})
            
        summary = summary_res.json().get("summary", "") if summary_res.status_code == 200 else "Error"
        keywords = keywords_res.json().get("keywords", []) if keywords_res.status_code == 200 else []
        
        # 3. Update Mayan Metadata (Optional: Add metadata types and values)
        # This requires setting up Metadata Types in Mayan first.
        
        return {
            "status": "success",
            "document_id": doc_id,
            "ai_analysis": {
                "summary": summary,
                "keywords": keywords
            }
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/documents")
async def list_documents(current_user: User = Depends(get_current_user)):
    mayan_token = get_mayan_token()
    if not mayan_token:
        raise HTTPException(status_code=500, detail="Could not connect to Mayan")
    
    headers = {"Authorization": f"Token {mayan_token}"}
    try:
        response = requests.get(f"{MAYAN_URL}documents/", headers=headers)
        return response.json()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
