from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel
import edge_tts

app = FastAPI()

VOICES = {
    "piseth": "km-KH-PisethNeural",
    "sreymom": "km-KH-SreymomNeural",
    # អាចហៅជាភាសាខ្មែរ ឬឈ្មោះពេញក៏បាន
    "ពិសិដ្ឋ": "km-KH-PisethNeural",
    "ស្រីមុំ": "km-KH-SreymomNeural",
    "km-KH-PisethNeural": "km-KH-PisethNeural",
    "km-KH-SreymomNeural": "km-KH-SreymomNeural",
}

class TTSRequest(BaseModel):
    text: str
    voice: str = "piseth"  # Default: ពិសិដ្ឋ (ប្រុស)

@app.get("/")
def home():
    return {
        "status": "Voice server is running",
        "available_voices": {
            "male (ប្រុស)": ["piseth", "ពិសិដ្ឋ", "km-KH-PisethNeural"],
            "female (ស្រី)": ["sreymom", "ស្រីមុំ", "km-KH-SreymomNeural"],
        },
    }

@app.post("/tts")
async def generate_speech(req: TTSRequest):
    if not req.text.strip():
        raise HTTPException(status_code=400, detail="Text is required")

    voice_key = req.voice.strip().lower() if req.voice.strip().isascii() else req.voice.strip()
    selected_voice = VOICES.get(voice_key)

    if not selected_voice:
        raise HTTPException(
            status_code=400,
            detail="Invalid voice. Use 'piseth' (ពិសិដ្ឋ) or 'sreymom' (ស្រីមុំ).",
        )

    try:
        communicate = edge_tts.Communicate(req.text, selected_voice)
        audio_bytes = b""
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio_bytes += chunk["data"]
        return Response(content=audio_bytes, media_type="audio/mpeg")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
        
