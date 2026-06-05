"""FastAPI application entry point."""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from backend.catalog import CatalogService
from backend.chat import ChatService
from backend.config import FRONTEND_DIR, WEBDATA_DIR
from backend.llm import DeepSeekError

app = FastAPI(title="Smart Lamps AI Consultant", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

catalog = CatalogService()
chat_service = ChatService(catalog)

images_dir = WEBDATA_DIR
if images_dir.exists():
    app.mount("/images", StaticFiles(directory=str(images_dir)), name="images")

if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")


class ChatStartRequest(BaseModel):
    session_id: str | None = None


class ChatStartResponse(BaseModel):
    session_id: str
    reply: str
    products: list[dict] = Field(default_factory=list)


class ChatRequest(BaseModel):
    session_id: str | None = None
    message: str = ""


class ChatResponse(BaseModel):
    session_id: str
    reply: str
    products: list[dict] = Field(default_factory=list)


@app.get("/")
async def index() -> FileResponse:
    """Serve chat page."""
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/api/health")
async def health() -> dict:
    """Health check."""
    return {"status": "ok", "products": len(catalog.get_all())}


@app.get("/api/catalog")
async def get_catalog() -> dict:
    """Return full catalog for debugging."""
    return {"products": catalog.get_all()}


@app.post("/api/chat/start", response_model=ChatStartResponse)
async def chat_start(request: ChatStartRequest | None = None) -> dict:
    """Start chat session with greeting."""
    session_id = request.session_id if request else None
    return chat_service.start(session_id)


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> dict:
    """Send user message and get AI reply."""
    try:
        return await chat_service.send_message(request.session_id, request.message)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except DeepSeekError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
