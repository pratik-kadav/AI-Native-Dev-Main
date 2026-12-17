import os
import pytest
from dotenv import load_dotenv

from app import create_app
from app.config import Config
from app.exceptions import AIServiceError
from app.services.ai_service import AIService
from app.services.rag_service import RAGService

load_dotenv(override=True)

pytestmark = pytest.mark.live


def _require_gemini_key():
    if not (os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")):
        pytest.skip("GEMINI_API_KEY / GOOGLE_API_KEY not set")


def test_live_rag_retrieval_and_refusal(tmp_path):
    _require_gemini_key()
    RAGService.reset_client()

    class LiveRagConfig(Config):
        TESTING = True
        SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
        RAG_CHROMA_DIR = str(tmp_path / "chroma_live")
        RAG_LOG_PATH = str(tmp_path / "rag_live.jsonl")

    app = create_app(LiveRagConfig)
    with app.app_context():
        try:
            # 1. Answerable domain question
            res_ok = AIService.answer_with_rag(
                "How close to my appointment start time am I locked out from cancelling online?",
                audience="patient",
            )
            assert res_ok["sufficient_context"] is True
            assert len(res_ok["cited_chunk_ids"]) >= 1

            # 2. Unanswerable out-of-domain question (must refuse rather than hallucinate)
            res_refuse = AIService.answer_with_rag(
                "What is the cafeteria's Tuesday lunch menu and parking garage fee?",
                audience="patient",
            )
            assert res_refuse["sufficient_context"] is False
            assert res_refuse["cited_chunk_ids"] == []
        except AIServiceError as e:
            if "503 UNAVAILABLE" in str(e):
                pytest.skip(f"Transient Gemini 503 during live RAG test: {e}")
            raise
        finally:
            RAGService.reset_client()
