import os
import json
import logging
from json.decoder import JSONDecodeError
from typing import Sequence
from google import genai
from google.genai import types
from google.genai.errors import APIError
from app.exceptions import AIServiceError
from app.validators.ai_validators import (
    validate_appointment_request,
    redact_pii,
    MalformedAIRequestError,
    clean_clinical_note_for_llm,
    validate_simplified_note,
    validate_rag_answer,
)
from app.utils_rate_limit import rate_limited
from app.services.appointment_service import AppointmentStateService

# Initialize the client (supports GEMINI_API_KEY from .env or GOOGLE_API_KEY)
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY"))
logger = logging.getLogger(__name__)

# Define Tool Definitions for the Model using correct SDK Types
tools: Sequence[types.Tool] = [
    types.Tool(function_declarations=[
        types.FunctionDeclaration(
            name="cancel_appointment",
            description="Cancel an existing appointment.",
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "appointment_id": types.Schema(type=types.Type.STRING, description="The ID of the appointment to cancel"),
                    "reason": types.Schema(type=types.Type.STRING, description="Reason for cancellation")
                },
                required=["appointment_id", "reason"]
            )
        ),
        types.FunctionDeclaration(
            name="get_appointment_status",
            description="Get the status of an appointment.",
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "appointment_id": types.Schema(type=types.Type.STRING, description="The ID of the appointment")
                },
                required=["appointment_id"]
            )
        )
    ])
]

# Response schema for intent classification fallback
intent_schema = types.Schema(
    type=types.Type.OBJECT,
    properties={
        "intent": types.Schema(
            type=types.Type.STRING,
            enum=["BOOK", "CANCEL", "RESCHEDULE", "STATUS", "OTHER"]
        ),
        "appointment_id": types.Schema(type=types.Type.STRING),
        "requested_date": types.Schema(type=types.Type.STRING),
        "reason": types.Schema(type=types.Type.STRING),
    },
    required=["intent"],
)

SUMMARIZE_PROMPT_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
    'prompts', 'app', 'summarize', 'summarize_v1.md'
)

RAG_PROMPT_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
    'prompts', 'app', 'rag', 'assistant_v1.md'
)

rag_response_schema = types.Schema(
    type=types.Type.OBJECT,
    properties={
        "answer": types.Schema(type=types.Type.STRING),
        "sufficient_context": types.Schema(type=types.Type.BOOLEAN),
        "cited_chunk_ids": types.Schema(
            type=types.Type.ARRAY,
            items=types.Schema(type=types.Type.STRING),
        ),
    },
    required=["answer", "sufficient_context", "cited_chunk_ids"],
)

simplify_response_schema = types.Schema(
    type=types.Type.OBJECT,
    properties={
        "plain_summary": types.Schema(type=types.Type.STRING),
        "key_takeaways": types.Schema(
            type=types.Type.ARRAY,
            items=types.Schema(type=types.Type.STRING),
        ),
        "next_steps": types.Schema(
            type=types.Type.ARRAY,
            items=types.Schema(type=types.Type.STRING),
        ),
        "terms_explained": types.Schema(
            type=types.Type.ARRAY,
            items=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "term": types.Schema(type=types.Type.STRING),
                    "plain_meaning": types.Schema(type=types.Type.STRING),
                },
                required=["term", "plain_meaning"],
            ),
        ),
    },
    required=["plain_summary", "key_takeaways", "next_steps", "terms_explained"],
)

class AIService:
    @staticmethod
    @rate_limited(limit_per_minute=5)
    def classify_and_extract(text, user=None, patient_token=None):
        try:
            # PII Redaction
            safe_text = redact_pii(text)

             # Escape potential breakout tags to prevent prompt injection
            sanitized_text = safe_text.replace("<", "&lt;").replace(">", "&gt;")
            
            # Structure content using SDK parts
            content_parts = [
                types.Part.from_text(text="Analyze the following appointment request and decide if a tool call is needed:"),
                types.Part.from_text(text="<request>"),
                types.Part.from_text(text=sanitized_text),
                types.Part.from_text(text="</request>")
            ]
            
            # Request content with tools enabled
            response = client.models.generate_content(
                model='gemini-3.1-flash-lite',
                contents=content_parts,
                config=types.GenerateContentConfig(
                    tools=list(tools) # Explicitly cast to list for SDK compatibility
                )
            )
            
            # [FIX] Nil-safety for AI response parsing
            if not response.candidates or not response.candidates[0].content or not response.candidates[0].content.parts:
                logger.warning("AI response missing content parts")
            elif response.candidates[0].content.parts[0].function_call:
                function_call = response.candidates[0].content.parts[0].function_call
                logger.info(f"AI requested tool call: {function_call.name} with args: {function_call.args}")
                
                # [FIX] Pass patient_token from request context, not untrusted model args
                return AIService._execute_tool(function_call.name, function_call.args, user=user, patient_token=patient_token)
            
            # If no tool, fallback to intent classification using the restored schema
            logger.info(f"No tool called, falling back to intent classification.")
            
            # Re-call model with schema for intent extraction
            response = client.models.generate_content(
                model='gemini-3.1-flash-lite',
                contents=content_parts,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=intent_schema
                )
            )
            data = json.loads(response.text or "{}")
            return validate_appointment_request(data)
            
        except MalformedAIRequestError:
            raise
        except JSONDecodeError as e:
            logger.error(f"Failed to parse AI response as JSON: {e}, Response: {response.text}")
            raise AIServiceError(f"AI Service Failure: Invalid JSON format")
        except APIError as e:
            logger.error(f"AI API Error: {e}")
            raise AIServiceError(f"AI Service Failure: API Error - {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected AI Service error: {e}")
            raise AIServiceError(f"AI Service Failure: {str(e)}")

    @staticmethod
    def _execute_tool(name, args, user=None, patient_token=None):
        # [FIX] Input validation
        if name == "cancel_appointment":
            appointment_id = args.get("appointment_id")
            reason = args.get("reason")
            
            # Validate types and existence
            if not isinstance(appointment_id, (int, str)):
                 raise AIServiceError("Invalid appointment_id format")
            if not isinstance(reason, str) or len(reason) > 500:
                raise AIServiceError("Invalid reason: must be string under 500 chars")
            
            # Use requested patient_token, ignore model args
            return AppointmentStateService.cancel_appointment(
                appointment_id=appointment_id, 
                user=user, 
                patient_token=patient_token,
                reason=reason
            )
            
        elif name == "get_appointment_status":
            appointment_id = args.get("appointment_id")
            if not isinstance(appointment_id, (int, str)):
                raise AIServiceError("Invalid appointment_id format")
            
            return AppointmentStateService.get_appointment_by_id(apt_id=appointment_id, user=user)
        
        else:
            raise AIServiceError(f"Unknown tool: {name}")

    @staticmethod
    def load_summarize_prompt() -> str:
        """Loads the versioned summarize_v1.md prompt artifact from disk."""
        with open(SUMMARIZE_PROMPT_PATH, 'r', encoding='utf-8') as f:
            return f.read()

    @staticmethod
    def _resolve_summarize_model(model_name=None) -> str:
        if model_name:
            return model_name
        try:
            from flask import current_app
            configured = current_app.config.get('GEMINI_SUMMARIZE_MODEL')
            if configured:
                return configured
        except RuntimeError:
            pass
        return os.environ.get('GEMINI_SUMMARIZE_MODEL', 'gemini-3.5-flash-lite')

    @staticmethod
    def simplify_clinical_note(raw_notes: str, model_name: str = None) -> dict:
        """
        Cleans a clinical note and simplifies it into a validated JSON summary
        using Gemini structured output (Tickets B3.1.1, B3.1.3, B3.2.1).
        """
        cleaned_note = clean_clinical_note_for_llm(raw_notes)
        system_prompt = AIService.load_summarize_prompt()
        resolved_model = AIService._resolve_summarize_model(model_name)

        response = None
        try:
            response = client.models.generate_content(
                model=resolved_model,
                contents=[
                    types.Part.from_text(
                        text=f"Simplify the following clinical note:\n<clinical_note>\n{cleaned_note}\n</clinical_note>"
                    )
                ],
                config=types.GenerateContentConfig(
                    system_instruction=system_prompt,
                    response_mime_type="application/json",
                    response_schema=simplify_response_schema,
                    temperature=0.2,
                ),
            )
            raw_text = (response.text or "").strip() if response else ""
            if raw_text.startswith("```"):
                # Strip accidental markdown code fences before parsing
                raw_text = raw_text.strip("`")
                if raw_text.lower().startswith("json"):
                    raw_text = raw_text[4:].strip()
            if not raw_text:
                raise AIServiceError(
                    "Empty response from AI model.",
                    "Unable to simplify right now. Your original clinical notes are shown above.",
                )

            parsed = json.loads(raw_text)
            return validate_simplified_note(parsed)
        except MalformedAIRequestError as e:
            logger.warning(f"Malformed simplified note output: {e}")
            raise AIServiceError(
                f"Malformed AI response: {e}",
                "Unable to simplify right now. Your original clinical notes are shown above.",
            )
        except JSONDecodeError as e:
            logger.error(f"Failed to parse simplified note JSON: {e}")
            raise AIServiceError(
                "Invalid JSON from AI model.",
                "Unable to simplify right now. Your original clinical notes are shown above.",
            )
        except AIServiceError:
            raise
        except APIError as e:
            logger.error(f"Gemini API error during note simplification: {e}")
            raise AIServiceError(
                f"AI API Error: {e}",
                "Unable to simplify right now. Your original clinical notes are shown above.",
            )
        except Exception as e:
            logger.error(f"Unexpected error during note simplification: {e}", exc_info=True)
            raise AIServiceError(
                f"AI Service Failure: {e}",
                "Unable to simplify right now. Your original clinical notes are shown above.",
            )

    @staticmethod
    def load_rag_prompt() -> str:
        with open(RAG_PROMPT_PATH, 'r', encoding='utf-8') as f:
            return f.read()

    @staticmethod
    def _resolve_rag_model(model_name=None) -> str:
        if model_name:
            return model_name
        try:
            from flask import current_app
            configured = current_app.config.get('GEMINI_RAG_MODEL')
            if configured:
                return configured
        except RuntimeError:
            pass
        return os.environ.get('GEMINI_RAG_MODEL', 'gemini-3.5-flash-lite')

    @staticmethod
    def answer_with_rag(raw_query: str, audience: str = "patient", top_k: int = 4, model_name: str = None) -> dict:
        """
        Layer 3: Executes hybrid retrieval -> grounded prompt -> schema-validated JSON answer,
        logs retrieved chunks + scores, and caches valid answers in ChromaDB `qa_cache`.
        """
        import time
        from app.services.rag_service import RAGService, clean_user_query, log_rag_event

        t0 = time.perf_counter()
        cleaned_query = clean_user_query(raw_query)
        retrieval = RAGService.retrieve_policy_chunks(cleaned_query, audience=audience, top_k=top_k)
        chunks = retrieval["chunks"]
        policy_version = retrieval["policy_version"]

        if not chunks:
            result = {
                "answer": "I don't have enough information in the clinic's policy documents to answer that accurately. Please contact clinic reception for help.",
                "sufficient_context": False,
                "cited_chunk_ids": [],
                "retrieved_chunks": [],
            }
            log_rag_event({
                "event_type": "rag_answer",
                "audience": audience,
                "query": cleaned_query,
                "cache_hit": False,
                "retrieved_chunks": [],
                "cited_chunk_ids": [],
                "sufficient_context": False,
                "policy_version": policy_version,
                "latency_ms": round((time.perf_counter() - t0) * 1000, 1),
            })
            return result

        context_xml = "\n".join(
            f'<chunk id="{c["chunk_id"]}" topic="{c["topic"]}" audience="{c["audience"]}">\n{c["text"]}\n</chunk>'
            for c in chunks
        )
        system_prompt = AIService.load_rag_prompt()
        resolved_model = AIService._resolve_rag_model(model_name)

        try:
            response = client.models.generate_content(
                model=resolved_model,
                contents=[
                    types.Part.from_text(
                        text=f"<context>\n{context_xml}\n</context>\n\n<question>\n{cleaned_query}\n</question>"
                    )
                ],
                config=types.GenerateContentConfig(
                    system_instruction=system_prompt,
                    response_mime_type="application/json",
                    response_schema=rag_response_schema,
                    temperature=0.1,
                ),
            )
            raw_text = (response.text or "").strip() if response else ""
            if raw_text.startswith("```"):
                raw_text = raw_text.strip("`")
                if raw_text.lower().startswith("json"):
                    raw_text = raw_text[4:].strip()
            if not raw_text:
                raise AIServiceError("Empty RAG response.", "Unable to reach the AI assistant right now.")

            parsed = json.loads(raw_text)
            validated = validate_rag_answer(parsed, [c["chunk_id"] for c in chunks])
        except (MalformedAIRequestError, JSONDecodeError) as e:
            logger.warning("Malformed RAG output: %s", e)
            raise AIServiceError(f"Malformed RAG response: {e}", "Unable to generate a verified answer right now.")
        except AIServiceError:
            raise
        except APIError as e:
            logger.error("Gemini API error during RAG: %s", e)
            raise AIServiceError(f"AI API Error: {e}", "Unable to reach the AI assistant right now.")
        except Exception as e:
            logger.error("Unexpected error during RAG: %s", e, exc_info=True)
            raise AIServiceError(f"AI Service Failure: {e}", "Unable to reach the AI assistant right now.")

        log_rag_event({
            "event_type": "rag_answer",
            "audience": audience,
            "query": cleaned_query,
            "cache_hit": False,
            "retrieved_chunks": [
                {
                    "chunk_id": c["chunk_id"],
                    "vector_score": c["vector_score"],
                    "keyword_score": c["keyword_score"],
                    "hybrid_score": c["hybrid_score"],
                }
                for c in chunks
            ],
            "cited_chunk_ids": validated["cited_chunk_ids"],
            "sufficient_context": validated["sufficient_context"],
            "model": resolved_model,
            "policy_version": policy_version,
            "latency_ms": round((time.perf_counter() - t0) * 1000, 1),
        })

        if validated["sufficient_context"]:
            try:
                RAGService.write_qa_cache(
                    cleaned_query=cleaned_query,
                    audience=audience,
                    answer=validated["answer"],
                    cited_chunk_ids=validated["cited_chunk_ids"],
                    policy_version=policy_version,
                )
            except Exception as cache_err:
                logger.warning("Failed to write QA cache (non-fatal): %s", cache_err)

        return {
            **validated,
            "retrieved_chunks": [
                {"chunk_id": c["chunk_id"], "section": c["section"], "hybrid_score": c["hybrid_score"]}
                for c in chunks
            ],
        }
