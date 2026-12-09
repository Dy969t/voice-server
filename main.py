from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel
import edge_tts

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def resolve_voice(raw_voice: str | None) -> str:
    if not raw_voice:
        return "km-KH-PisethNeural"

    v = raw_voice.strip().lower()

    # Check female indicators first
    if (
        "sreymom" in v
        or "ស្រីមុំ" in raw_voice
        or "female" in v
        or "ស្រី" in raw_voice
        or "woman" in v
        or "girl" in v
    ):
        return "km-KH-SreymomNeural"

    # Check male indicators
    if (
        "piseth" in v
        or "ពិសិដ្ឋ" in raw_voice
        or "male" in v
        or "ប្រុស" in raw_voice
        or "man" in v
        or "boy" in v
    ):
        return "km-KH-PisethNeural"

    # Default fallback so lines don't fail with 400
    return "km-KH-PisethNeural"

class TTSRequest(BaseModel):
    text: str
    voice: str = "piseth"

@app.api_route("/", methods=["GET", "HEAD"])
@app.api_route("/health", methods=["GET", "HEAD"])
@app.api_route("/status", methods=["GET", "HEAD"])
@app.api_route("/ping", methods=["GET", "HEAD"])
def home():
    return {
        "status": "ok",
        "online": True,
        "server_status": "Voice server is running",
        "available_voices": {
            "male (ប្រុស)": ["piseth", "ពិសិដ្ឋ", "km-KH-PisethNeural"],
            "female (ស្រី)": ["sreymom", "ស្រីមុំ", "km-KH-SreymomNeural"],
        },
    }

@app.get("/voices")
def get_voices():
    return {
        "voices": [
            {"id": "piseth", "name": "ពិសិដ្ឋ (ប្រុស)", "voice": "km-KH-PisethNeural"},
            {"id": "sreymom", "name": "ស្រីមុំ (ស្រី)", "voice": "km-KH-SreymomNeural"},
        ]
    }

@app.post("/tts")
async def generate_speech(req: TTSRequest):
    if not req.text.strip():
        raise HTTPException(status_code=400, detail="Text is required")

    selected_voice = resolve_voice(req.voice)

    try:
        communicate = edge_tts.Communicate(req.text, selected_voice)
        audio_bytes = b""
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio_bytes += chunk["data"]
        return Response(content=audio_bytes, media_type="audio/mpeg")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.api_route("/{full_path:path}", methods=["GET", "HEAD"])
async def fallback_check(full_path: str, request: Request):
    return {
        "status": "ok",
        "online": True,
        "path": f"/{full_path}",
    }
    
