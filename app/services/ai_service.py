import os
import json
import logging
from json.decoder import JSONDecodeError
from typing import Sequence
from google import genai
from google.genai import types
from google.genai.errors import APIError
from app.exceptions import AIServiceError
from app.validators.ai_validators import validate_appointment_request, redact_pii, MalformedAIRequestError
from app.utils_rate_limit import rate_limited
from app.services.appointment_service import AppointmentStateService

# Initialize the client
client = genai.Client(api_key=os.environ.get("GOOGLE_API_KEY"))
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
