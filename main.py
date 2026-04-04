from fastapi import FastAPI, HTTPException, UploadFile, File
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import google.generativeai as genai
import httpx
from dotenv import load_dotenv
import os
import io
import json

load_dotenv()

app = FastAPI(title="LLM Backend API", version="1.0.0")

# Configure Gemini
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
gemini_model = genai.GenerativeModel('gemini-2.5-flash')

# Initialize OCR Reader (loads model to memory)
ocr_reader = None

# Grok API endpoint (using xAI API)
GROK_API_URL = "https://api.x.ai/v1/chat/completions"
GROK_HEADERS = {"Authorization": f"Bearer {os.getenv('GROK_API_KEY')}", "Content-Type": "application/json"}

class ChatRequest(BaseModel):
    message: str
    model: Optional[str] = "gemini"  # 'gemini' or 'grok'
    max_tokens: Optional[int] = 1000

class ChatResponse(BaseModel):
    response: str
    model_used: str

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    try:
        if request.model == "gemini" or not request.model:
            # Use Gemini as primary
            response = gemini_model.generate_content(request.message)
            return ChatResponse(response=str(response.text), model_used="gemini")
        elif request.model == "grok":
            async with httpx.AsyncClient() as client:
                payload = {
                    "messages": [{"role": "user", "content": request.message}],
                    "model": "grok-beta",
                    "max_tokens": request.max_tokens
                }
                resp = await client.post(GROK_API_URL, headers=GROK_HEADERS, json=payload)
                resp.raise_for_status()
                data = resp.json()
                return ChatResponse(response=data["choices"][0]["message"]["content"], model_used="grok")
        else:
            raise HTTPException(status_code=400, detail="Invalid model. Use 'gemini' or 'grok'")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

class OCRResponse(BaseModel):
    text: str
    success: bool

@app.post("/ocr", response_model=OCRResponse)
async def process_ocr(file: UploadFile = File(...)):
    global ocr_reader
    if ocr_reader is None:
        try:
            import easyocr
            print("Initializing OCR reader...")
            ocr_reader = easyocr.Reader(['en'], gpu=False, verbose=False)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to load OCR engine: {e}")
    
    try:
        # Read image file as bytes
        image_bytes = await file.read()
        
        # Run OCR
        results = ocr_reader.readtext(image_bytes)
        
        if not results:
            return OCRResponse(text="", success=False)
            
        # Extract text from results (detail=1 format: [[bbox, text, conf], ...])
        # Note: easyocr readtext result is a list of tuples containing (box, text, confidence)
        texts = [result[1] for result in results if len(result) > 1]
        extracted_text = ' '.join(texts)
        
        return OCRResponse(text=extracted_text, success=True)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"OCR processing failed: {str(e)}")

class ExtractorField(BaseModel):
    name: str
    description: str

class ExtractionRequest(BaseModel):
    transcript: str
    fields: List[ExtractorField]

@app.post("/extract")
async def extract_data(request: ExtractionRequest) -> Dict[str, Any]:
    try:
        # Construct the extraction prompt dynamically
        prompt = (
            "You are an expert data extraction assistant. Given a text transcript and a list of fields to extract "
            "with their descriptions, you must extract the requested information exactly as described.\\n\\n"
            "Return ONLY a valid JSON object matching the requested fields perfectly. "
            "Do not include any markdown formatting like ```json, just the raw JSON object string.\\n\\n"
            "FIELDS TO EXTRACT:\\n"
        )
        
        for field in request.fields:
            prompt += f'- "{field.name}": {field.description}\\n'
            
        prompt += f"\\nTRANSCRIPT:\\n{request.transcript}\\n"
        
        # Use Gemini to generate content
        response = gemini_model.generate_content(prompt)
        response_text = response.text.strip()
        
        # Strip potential markdown formatting if the LLM includes it despite instructions
        if response_text.startswith("```json"):
            response_text = response_text[7:]
        elif response_text.startswith("```"):
            response_text = response_text[3:]
            
        if response_text.endswith("```"):
            response_text = response_text[:-3]
            
        response_text = response_text.strip()
        
        # Parse the JSON and return
        extracted_data = json.loads(response_text)
        return extracted_data
        
    except json.JSONDecodeError:
        raise HTTPException(status_code=500, detail="The LLM response could not be parsed as valid JSON.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
async def root():
    return {"message": "LLM Backend API is running", "primary_model": "Gemini", "secondary_model": "Grok"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)









