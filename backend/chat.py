"""Chat session management."""
import uuid
from dataclasses import dataclass, field

from backend.catalog import CatalogService
from backend.llm import DeepSeekError, chat_completion
from backend.prompt import GREETING, build_system_prompt


@dataclass
class Session:
    """In-memory chat session."""

    session_id: str
    messages: list[dict[str, str]] = field(default_factory=list)
    started: bool = False


class ChatService:
    """Manages chat sessions and LLM dialogue."""

    def __init__(self, catalog: CatalogService) -> None:
        self._catalog = catalog
        self._sessions: dict[str, Session] = {}
        self._system_prompt = build_system_prompt(catalog)

    def _get_session(self, session_id: str | None) -> Session:
        """Get or create session."""
        if session_id and session_id in self._sessions:
            return self._sessions[session_id]

        new_id = session_id or str(uuid.uuid4())
        session = Session(session_id=new_id)
        self._sessions[new_id] = session
        return session

    def start(self, session_id: str | None = None) -> dict:
        """Initialize session with greeting."""
        session = self._get_session(session_id)
        if not session.started:
            session.messages = [{"role": "assistant", "content": GREETING}]
            session.started = True

        return {
            "session_id": session.session_id,
            "reply": GREETING,
            "products": [],
        }

    async def send_message(self, session_id: str | None, message: str) -> dict:
        """Process user message and return assistant reply."""
        text = (message or "").strip()
        if not text:
            raise ValueError("Сообщение не может быть пустым")

        session = self._get_session(session_id)
        if not session.started:
            self.start(session.session_id)

        session.messages.append({"role": "user", "content": text})

        llm_messages = [{"role": "system", "content": self._system_prompt}]
        llm_messages.extend(session.messages)

        try:
            reply = await chat_completion(llm_messages)
        except DeepSeekError as exc:
            session.messages.pop()
            raise exc

        session.messages.append({"role": "assistant", "content": reply})
        products = self._catalog.find_mentioned_products(reply)

        return {
            "session_id": session.session_id,
            "reply": reply,
            "products": [
                {
                    "sku": p["sku"],
                    "name": p["name"],
                    "series": p["series"],
                    "price_rub": p["price_rub"],
                    "quantity_total": p["quantity_total"],
                    "in_stock": p["in_stock"],
                    "power_w": p["power_w"],
                    "lumens": p["lumens"],
                    "image_urls": p["image_urls"],
                }
                for p in products
            ],
        }
