from flask import Blueprint, request
from flask_login import current_user

from app.exceptions import ValidationError
from app.services.ai_service import AIService
from app.services.rag_chunker import get_static_faqs
from app.services.rag_service import RAGService
from app.utils import rate_limit
from app.validators.ai_validators import MalformedAIRequestError

assistant_bp = Blueprint("assistant", __name__, url_prefix="/api/v1/assistant")


def _resolve_audience() -> str:
    if current_user.is_authenticated and getattr(current_user, "role", None) in (
        "PRACTITIONER",
        "CLINIC_RECEPTIONIST",
        "CLINIC_ADMINISTRATOR",
    ):
        return current_user.role
    return "patient"


@assistant_bp.route("/faqs", methods=["GET"])
def list_faqs():
    audience = _resolve_audience()
    return {"status": "success", "audience": audience, "faqs": get_static_faqs(audience)}


@assistant_bp.route("/ask-cache", methods=["POST"])
@rate_limit(limit=20, window=60)
def ask_cache():
    data = request.get_json(silent=True) or {}
    question = data.get("question", "")
    audience = _resolve_audience()
    try:
        result = RAGService.search_qa_cache(question, audience=audience)
    except MalformedAIRequestError as e:
        raise ValidationError(str(e), "Please enter a question.")
    return {"status": "success", "audience": audience, **result}


@assistant_bp.route("/ask-ai", methods=["POST"])
@rate_limit(limit=10, window=60)
def ask_ai():
    data = request.get_json(silent=True) or {}
    question = data.get("question", "")
    audience = _resolve_audience()
    try:
        result = AIService.answer_with_rag(question, audience=audience)
    except MalformedAIRequestError as e:
        raise ValidationError(str(e), "Please enter a question.")
    return {"status": "success", "audience": audience, **result}
