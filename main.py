from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel
import edge_tts
import asyncio

app = FastAPI()

class TTSRequest(BaseModel):
    text: str
    voice: str = "km-KH-PisethNeural"  # ឧទាហរណ៍សំឡេង (អាចប្ដូរតាម voice list របស់ edge-tts)

@app.get("/")
def home():
    return {"status": "Voice server is running"}

@app.post("/tts")
async def generate_speech(req: TTSRequest):
    if not req.text.strip():
        raise HTTPException(status_code=400, detail="Text is required")
    try:
        communicate = edge_tts.Communicate(req.text, req.voice)
        audio_bytes = b""
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio_bytes += chunk["data"]
        return Response(content=audio_bytes, media_type="audio/mpeg")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
      
