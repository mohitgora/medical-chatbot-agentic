
import base64
import secrets
import edge_tts

from pathlib import Path
from uuid import uuid4

from fastapi import (
    FastAPI, File, Header, HTTPException, UploadFile
)
from fastapi.responses import HTMLResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from pydantic import BaseModel, Field

from google import genai
from google.genai import types

from app.config import settings
from app.agent import graph


ROOT = Path(__file__).resolve().parent.parent

app = FastAPI(
    title="Medical Agent Educational API",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins.split(","),
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=[
        "Authorization",
        "Content-Type",
        "X-Conversation-ID"
    ]
)

app.mount(
    "/static",
    StaticFiles(directory=ROOT / "static"),
    name="static"
)


# Chat request schema
class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    history: list[dict[str, str]] = Field(
        default_factory=list,
        max_length=10
    )
    image_data: str | None = None


# API authentication
def auth(authorization: str | None):
    if settings.api_token and not secrets.compare_digest(
        authorization or "",
        f"Bearer {settings.api_token}"
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid API token"
        )


# Gemini client
def get_google_client():
    return genai.Client(
        api_key=settings.google_api_key
    )


# Gemini image analysis
def inspect_image(data):
    if not data:
        return ""

    try:
        header, payload = data.split(",", 1)
        mime = header.split(";")[0].split(":")[1]

        raw = base64.b64decode(
            payload,
            validate=True
        )

        if mime not in (
            "image/jpeg",
            "image/png",
            "image/webp"
        ) or len(raw) > 5_000_000:

            raise ValueError(
                "Only JPEG/PNG/WebP under 5MB supported"
            )

    except (ValueError, IndexError) as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid image: {exc}"
        )

    client = get_google_client()

    result = client.models.generate_content(
        model=settings.google_vision_model,
        contents=[
            types.Part.from_bytes(
                data=raw,
                mime_type=mime
            ),
            (
                "Describe only objectively visible "
                "medical-relevant features. "
                "Do not diagnose, estimate severity, "
                "or assert absence of illness. "
                "If image unclear, say so."
            )
        ]
    )

    return result.text or ""


# Home page
@app.get("/", response_class=HTMLResponse)
def home():
    return (
        ROOT / "templates" / "index.html"
    ).read_text(encoding="utf-8")


# Health check endpoint
@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "configured": bool(
            settings.google_api_key
            and settings.pinecone_api_key
        ),
        "tavily": bool(settings.tavily_api_key)
    }


# Main chatbot endpoint
@app.post("/api/chat")
def chat(
    payload: ChatRequest,
    authorization: str | None = Header(default=None),
    conversation_id: str | None = Header(
        default=None,
        alias="X-Conversation-ID"
    )
):

    auth(authorization)

    if not settings.google_api_key or not settings.pinecone_api_key:
        raise HTTPException(
            503,
            "Set GOOGLE_API_KEY and PINECONE_API_KEY in .env"
        )

    history = [
        x for x in payload.history
        if x.get("role") in ("user", "assistant")
        and isinstance(x.get("content"), str)
    ][:10]

    # SQLite persistent memory
    thread_id = conversation_id or str(uuid4())

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    try:
        observation = inspect_image(payload.image_data)

        state = graph.invoke(
            {
                "question": payload.message,
                "history": history,
                "image_description": observation,
                "kb": [],
                "web": [],
                "answer": "",
                "route": ""
            },
            config=config
        )

        return {
            "answer": state["answer"],

            "sources": [
                {
                    "type": "pdf",
                    "page": x["page"],
                    "score": x["score"]
                }
                for x in state["kb"]
            ] + [
                {
                    "type": "web",
                    "url": x["url"],
                    "title": x["title"]
                }
                for x in state["web"]
            ],

            "tools": ["pinecone"] + (
                ["tavily"]
                if state["route"] == "web"
                and settings.tavily_api_key
                else []
            ) + (
                ["vision"] if observation else []
            ),

            "conversation_id": thread_id
        }

    except HTTPException:
        raise

    except Exception as exc:
        print("Chat error:", repr(exc), flush=True)

        raise HTTPException(
            502,
            "AI service failed. Check server logs, "
            "credentials, Pinecone index, and connectivity."
        )


# Speech-to-Text using Gemini
@app.post("/api/transcribe")
async def transcribe(
    file: UploadFile = File(...),
    authorization: str | None = Header(default=None)
):

    auth(authorization)

    data = await file.read(10_000_001)

    if len(data) > 10_000_000:
        raise HTTPException(
            413,
            "Audio exceeds 10 MB"
        )

    mime = (file.content_type or "audio/webm").split(";")[0]

    if mime == "video/webm":
        mime = "audio/webm"

    if not mime.startswith("audio/") or not data:
        raise HTTPException(400, "Invalid audio file")

    try:
        client = get_google_client()

        result = await client.aio.models.generate_content(
            model=settings.google_chat_model,
            contents=[
                types.Part.from_bytes(
                    data=data,
                    mime_type=mime
                ),
                (
                    "Transcribe this audio accurately. "
                    "Keep the original spoken language. "
                    "Return only the transcription. "
                    "Do not answer the spoken question."
                )
            ]
        )

        return {
            "text": result.text or ""
        }

    except Exception as exc:
        print("Transcription error:", repr(exc), flush=True)

        raise HTTPException(
            502,
            "Speech transcription unavailable"
        )


# Text-to-Speech using Edge TTS
@app.post("/api/speak")
async def speak(
    payload: dict,
    authorization: str | None = Header(default=None)
):

    auth(authorization)

    text = str(payload.get("text", ""))[:3000]

    if not text.strip():
        raise HTTPException(400, "Missing text")

    try:
        communicate = edge_tts.Communicate(
            text=text,
            voice="en-IN-NeerjaNeural"
        )

        audio_data = bytearray()

        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio_data.extend(chunk["data"])

        return Response(
            content=bytes(audio_data),
            media_type="audio/mpeg"
        )

    except Exception as exc:
        print("Speech error:", repr(exc), flush=True)

        raise HTTPException(
            502,
            "Speech synthesis unavailable"
        )
