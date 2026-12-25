from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel
import edge_tts

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

VOICES = {
    "swara": "hi-IN-SwaraNeural",
    "madhur": "hi-IN-MadhurNeural",
    "neerja": "en-IN-NeerjaNeural",
    "prabhat": "en-IN-PrabhatNeural",
    "hemkala": "ne-NP-HemkalaNeural",
    "sagar": "ne-NP-SagarNeural",
}

class TTSReq(BaseModel):
    text: str
    voice: str = "swara"
    rate: str = "+0%"

@app.get("/")
def home():
    return {"status": "ok", "service": "SomniaAI Free Edge-TTS"}

@app.post("/tts")
async def tts(req: TTSReq):
    txt = (req.text or "").strip()
    if not txt:
        raise HTTPException(400, "Empty text")
    voice_id = VOICES.get(req.voice.lower(), "hi-IN-SwaraNeural")
    comm = edge_tts.Communicate(txt[:1800], voice_id, rate=req.rate)
    audio = bytearray()
    async for chunk in comm.stream():
        if chunk["type"] == "audio":
            audio.extend(chunk["data"])
    return Response(content=bytes(audio), media_type="audio/mpeg")
