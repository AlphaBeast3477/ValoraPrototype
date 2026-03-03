import os
import google.generativeai as genai
from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from database import engine, get_db, Base

from ValoraEngine.insight_generator import generate_targeted_insight
from ValoraEngine.kpi_manager import process_daily_kpis
from ValoraEngine.context_manager import save_or_update_context

# Initialize DB tables on startup
Base.metadata.create_all(bind=engine)

# Setup Gemini
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel('gemini-2.5-flash-lite')

app = FastAPI()

class ChatRequest(BaseModel):
    message: str

@app.post("/chat/")
async def quick_chat(request: ChatRequest, db: Session = Depends(get_db)):
    try:
        response = model.generate_content(request.message)
        # You can now easily save this to the 'db' session if needed
        return {"response": response.text}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/submit-survey/{res_id}")
async def submit_survey(res_id: int, data: dict, db: Session = Depends(get_db)):
    return process_daily_kpis(db, data, res_id)

@app.post("/update-profile/{res_id}")
async def update_profile(res_id: int, data: dict, db: Session = Depends(get_db)):
    return save_or_update_context(db, data, res_id)

@app.post("/generate-insights/{res_id}")
async def get_ai_advice(res_id: int, db: Session = Depends(get_db)):
    try:
        # 1. Engine creates the context-rich prompt
        prompt = generate_targeted_insight(db, res_id)
        
        # Guard clause if profile isn't set up
        if "set up your Restaurant Profile" in prompt:
            return {"ai_insight": prompt}

        # 2. Call the AI
        response = model.generate_content(prompt)
        
        return {"ai_insight": response.text}
    except Exception as e:
        print(f"Error in AI generation: {e}")
        raise HTTPException(status_code=500, detail="Valora's brain is a bit foggy. Try again in a second!")