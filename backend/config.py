"""Application configuration."""
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR / ".env")

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
DEEPSEEK_API_URL = "https://api.deepseek.com/chat/completions"
DEEPSEEK_MODEL = "deepseek-chat"

CATALOG_PATH = ROOT_DIR / "docs" / "catalog_parsed.json"
KNOWLEDGE_PATH = ROOT_DIR / "docs" / "AI_AGENT_KNOWLEDGE.md"
WEBDATA_DIR = ROOT_DIR / "webdata" / "webdata"
FRONTEND_DIR = ROOT_DIR / "frontend"
