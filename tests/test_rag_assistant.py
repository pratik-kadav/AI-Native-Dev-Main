import json
import re
from unittest.mock import MagicMock, patch
import numpy as np
import pytest

from app.services.rag_chunker import filter_safe_codeblocks, load_knowledge_chunks
from app.services.rag_service import RAGService, clean_user_query
from app.validators.ai_validators import MalformedAIRequestError, validate_rag_answer


def _deterministic_embed(texts):
    """Offline 128-dim normalized bag-of-words embedding for real ChromaDB testing."""
    vecs = []
    for text in texts:
        v = np.zeros(128, dtype=np.float32)
        for tok in re.findall(r"[a-z0-9_]+", text.lower()):
            idx = sum((i + 1) * ord(c) for i, c in enumerate(tok)) % 128
            v[idx] += 1.0
        norm = np.linalg.norm(v)
        if norm > 0:
            v = v / norm
        else:
            v[0] = 1.0
        vecs.append(v.tolist())
    return vecs


def test_filter_safe_codeblocks_and_boundary_chunking():
    raw_doc = (
        "## Safe Section\n"
        "```bash\n"
        "flask db upgrade\n"
        "```\n"
        "```python\n"
        "API_KEY = 'secret123'\n"
        "```\n"
    )
    filtered = filter_safe_codeblocks(raw_doc)
    assert "flask db upgrade" in filtered
    assert "secret123" not in filtered
    assert "[CODEBLOCK_REDACTED]" in filtered

    chunks, version = load_knowledge_chunks()
    assert len(chunks) >= 20
    assert len(version) == 16
    assert any(c.audience == "patient" and "2-Hour Cancellation" in c.section for c in chunks)
    assert any(c.audience == "CLINIC_RECEPTIONIST" for c in chunks)
    assert any(c.source_file == "app/services/booking_service.py" for c in chunks)

    # Verify static FAQ file has at least 20 curated entries across roles
    import json as _json
    with open("knowledge/faqs.json", "r", encoding="utf-8") as f:
        faqs_by_role = _json.load(f)
    total_faqs = sum(len(v) for v in faqs_by_role.values())
    assert total_faqs >= 20


def test_clean_user_query_and_validate_rag_answer():
    cleaned = clean_user_query("  Email me at a@b.com <script>alert(1)</script>  ")
    assert "[EMAIL_REDACTED]" in cleaned
    assert "&lt;script&gt;" in cleaned

    with pytest.raises(MalformedAIRequestError):
        clean_user_query("   ")

    valid = validate_rag_answer(
        {"answer": "You can cancel > 2 hours before.", "sufficient_context": True, "cited_chunk_ids": ["c1"]},
        allowed_chunk_ids=["c1", "c2"],
    )
    assert valid["sufficient_context"] is True

    # Reject hallucinated citation IDs
    with pytest.raises(MalformedAIRequestError, match="non-retrieved"):
        validate_rag_answer(
            {"answer": "Fake", "sufficient_context": True, "cited_chunk_ids": ["invented_chunk"]},
            allowed_chunk_ids=["c1"],
        )


def test_three_layer_assistant_flow_cache_rag_and_logging(app, client, tmp_path):
    RAGService.reset_client()
    log_file = tmp_path / "rag_retrieval.jsonl"
    app.config["RAG_CHROMA_DIR"] = str(tmp_path / "chroma")
    app.config["RAG_LOG_PATH"] = str(log_file)
    app.config["RAG_CACHE_THRESHOLD"] = 0.80

    # 1. Layer 1: Static FAQs scoped by audience (patient vs practitioner)
    res_faq = client.get("/api/v1/assistant/faqs")
    assert res_faq.status_code == 200
    assert res_faq.get_json()["audience"] == "patient"
    assert len(res_faq.get_json()["faqs"]) >= 3

    with patch.object(RAGService, "embed_texts", side_effect=_deterministic_embed):
        # 2. Layer 2: Cache miss on first ask
        res_miss = client.post("/api/v1/assistant/ask-cache", json={"question": "Can I cancel 1 hour before my appointment?"})
        assert res_miss.status_code == 200
        assert res_miss.get_json()["hit"] is False

        # 3. Layer 3: "Try with AI" retrieves patient-scoped chunks, validates JSON, and caches
        def _mock_generate(**kwargs):
            prompt_txt = kwargs["contents"][0].text
            cited = re.findall(r'<chunk id="([^"]+)"', prompt_txt)[:1]
            resp = MagicMock()
            resp.text = json.dumps({
                "answer": "Self-service cancellation is locked within 2 hours of start_time; please contact reception.",
                "sufficient_context": True,
                "cited_chunk_ids": cited,
            })
            return resp

        with patch("app.services.ai_service.client.models.generate_content", side_effect=_mock_generate) as mock_gen:
            res_ai = client.post("/api/v1/assistant/ask-ai", json={"question": "Can I cancel 1 hour before my appointment?"})
            assert res_ai.status_code == 200
            ai_json = res_ai.get_json()
            assert ai_json["sufficient_context"] is True
            assert "2 hours" in ai_json["answer"]
            assert mock_gen.call_count == 1

        # 4. Subsequent identical/similar patient question hits Semantic Cache!
        res_hit = client.post("/api/v1/assistant/ask-cache", json={"question": "Can I cancel 1 hour before my appointment?"})
        assert res_hit.status_code == 200
        hit_json = res_hit.get_json()
        assert hit_json["hit"] is True
        assert hit_json["similarity"] >= 0.80
        assert "2 hours" in hit_json["answer"]

        # 5. Audience isolation: Practitioner does NOT hit patient's cached answer,
        #    but CAN retrieve patient-facing policy chunks (e.g. 2-hour cancellation lockout)
        client.post("/auth/login", data={"username": "dr_test", "password": "pass"})
        res_doc_miss = client.post("/api/v1/assistant/ask-cache", json={"question": "Can I cancel 1 hour before my appointment?"})
        assert res_doc_miss.status_code == 200
        assert res_doc_miss.get_json()["hit"] is False

        doc_retrieval = RAGService.retrieve_policy_chunks(
            "can i cancel an appointment just before an hour of its scheduled time?",
            audience="PRACTITIONER",
        )
        assert any("2-Hour Cancellation" in c["section"] for c in doc_retrieval["chunks"])

    # 6. Verify retrieval log recorded events
    assert log_file.exists()
    lines = [json.loads(line) for line in log_file.read_text(encoding="utf-8").splitlines() if line.strip()]
    assert any(e["event_type"] == "rag_answer" and e["cited_chunk_ids"] for e in lines)
    assert any(e["event_type"] == "cache_lookup" and e["cache_hit"] is True for e in lines)

    RAGService.reset_client()
