import pytest
from datetime import datetime, timedelta
from app.services.ai_service import AIService
from app.validators.ai_validators import validate_appointment_request, redact_pii, MalformedAIRequestError
from app.models import Patient, Practitioner, Appointment, db
from unittest.mock import MagicMock, patch

# --- redact_pii Tests ---

def test_redact_pii_email():
    assert redact_pii("Contact me at test@example.com") == "Contact me at [EMAIL_REDACTED]"
    assert redact_pii("Contact me at test@example.co.uk") == "Contact me at [EMAIL_REDACTED]"
    assert redact_pii("Contact me at test@example.IO") == "Contact me at [EMAIL_REDACTED]"

def test_redact_pii_phones():
    assert redact_pii("call 555-123-4567") == "call [PHONE_REDACTED]"
    assert redact_pii("call 555.123.4567") == "call [PHONE_REDACTED]"
    assert redact_pii("call (555) 123-4567") == "call [PHONE_REDACTED]"
    assert redact_pii("call 555 123 4567") == "call [PHONE_REDACTED]"
    assert redact_pii("call +1-555-123-4567") == "call [PHONE_REDACTED]"

def test_redact_pii_no_redaction():
    text = "This is a clean string with no PII."
    assert redact_pii(text) == text

def test_redact_pii_over_redaction_acknowledgement():
    # As noted in the docstring, over-redaction is the safe direction.
    assert redact_pii("patient NHS 943-476-5919 needs review") == "patient NHS [PHONE_REDACTED] needs review"

# --- Validator Tests ---

# Mock valid responses
def test_valid_book_request():
    mock_data = {"intent": "BOOK", "reason": "Checkup"}
    assert validate_appointment_request(mock_data) == mock_data

def test_valid_cancel_request():
    mock_data = {"intent": "CANCEL", "appointment_id": "APPT-123"}
    assert validate_appointment_request(mock_data) == mock_data

# Test Malformed Response Handling (Direct Validator)
def test_invalid_intent():
    mock_data = {"intent": "INVALID"}
    with pytest.raises(MalformedAIRequestError, match="Invalid intent"):
        validate_appointment_request(mock_data)

def test_missing_required_field():
    mock_data = {"reason": "No intent"}
    with pytest.raises(MalformedAIRequestError, match="Missing required field"):
        validate_appointment_request(mock_data)

def test_wrong_type():
    mock_data = {"intent": "BOOK", "appointment_id": 123} # Should be string
    with pytest.raises(MalformedAIRequestError, match="must be a string"):
        validate_appointment_request(mock_data)

# Test Malformed Response Handling (via classify_and_extract)
@patch("app.services.ai_service.client.models.generate_content")
def test_classify_and_extract_propagates_malformed_error(mock_generate):
    # Setup mock to return a JSON that will fail validation
    mock_response = MagicMock()
    mock_response.text = '{"intent": "INVALID"}'
    
    # Ensure function_call is None to avoid tool-call logic
    mock_candidate = MagicMock()
    mock_part = MagicMock()
    mock_part.function_call = None
    mock_candidate.content.parts = [mock_part]
    mock_response.candidates = [mock_candidate]
    
    mock_generate.return_value = mock_response
    
    # AIService logic will call validate_appointment_request(data) which should raise MalformedAIRequestError
    with pytest.raises(MalformedAIRequestError, match="Invalid intent"):
        AIService.classify_and_extract("some text")
# Test Tool Calling Logic (Directly testing _execute_tool)
def test_execute_tool_get_status():
    with patch('app.services.appointment_service.AppointmentStateService.get_appointment_by_id') as mock_get:
        mock_get.return_value = {"id": "APPT-123", "status": "CONFIRMED"}
        
        args = {"appointment_id": "APPT-123"}
        result = AIService._execute_tool("get_appointment_status", args)
        
        mock_get.assert_called_once_with(apt_id="APPT-123", user=None)
        assert result["status"] == "CONFIRMED"

# Integration test for get_appointment_status using real DB
def test_integration_get_appointment_status(app):
    with app.app_context():
        # Setup: Create patient, practitioner, and appointment
        patient = Patient(name="John Doe", dob=datetime(1990, 1, 1), contact_info="555-555-5555")
        practitioner = Practitioner.query.filter_by(name="Dr. Test").first()
        db.session.add(patient)
        db.session.commit()
        
        # Create an authorized user (owner)
        from app.models import User
        user = User(id=patient.id, username="patient_user", role="PATIENT")
        
        appointment = Appointment(
            patient_id=patient.id,
            practitioner_id=practitioner.id,
            start_time=datetime.now(),
            end_time=datetime.now() + timedelta(hours=1),
            status="SCHEDULED",
            secure_token="unique-token-123"
        )
        db.session.add(appointment)
        db.session.commit()
        apt_id = str(appointment.id)
        
        # Act
        from app.services.appointment_service import AppointmentStateService
        
        print(f"\n[TEST INFO] Get status input apt_id: {apt_id}")
        # THIS CALL IS AUTHORIZED NOW
        result = AppointmentStateService.get_appointment_by_id(apt_id=apt_id, user=user)
        print(f"[TEST INFO] Get status tool output: {result}")
        
        # Assert
        assert result["status"] == "SCHEDULED"
        assert str(result["id"]) == apt_id

# Integration test for cancel_appointment using real DB
def test_integration_cancel_appointment(app):
    with app.app_context():
        # Setup: Create patient, practitioner, and appointment
        patient = Patient(name="Jane Doe", dob=datetime(1995, 5, 5), contact_info="555-555-6666")
        practitioner = Practitioner.query.filter_by(name="Dr. Test").first()
        db.session.add(patient)
        db.session.commit()
        
        token = "unique-token-456"
        appointment = Appointment(
            patient_id=patient.id,
            practitioner_id=practitioner.id,
            start_time=datetime.now() + timedelta(days=1),
            end_time=datetime.now() + timedelta(days=1, hours=1),
            status="SCHEDULED",
            secure_token=token
        )
        db.session.add(appointment)
        db.session.commit()
        apt_id = str(appointment.id)
        
        # Act
        from app.services.appointment_service import AppointmentStateService
        
        print(f"\n[TEST INFO] Cancel input apt_id: {apt_id}, token: {token}")
        result = AppointmentStateService.cancel_appointment(
            appointment_id=apt_id,
            patient_token=token
        )
        print(f"[TEST INFO] Cancel tool output: {result}")
        
        # Assert
        assert result["status"] == "CANCELLED"

# Orchestration tests for AIService.classify_and_extract
def test_classify_and_extract_tool_call():
    with patch('app.services.ai_service.client.models.generate_content') as mock_genai, \
         patch('app.services.ai_service.AIService._execute_tool') as mock_execute:
        
        # Mock response with function call
        mock_response = MagicMock()
        mock_response.candidates = [MagicMock()]
        mock_response.candidates[0].content.parts = [MagicMock()]
        
        # Create function_call mock and explicitly set the name property
        f_call = MagicMock()
        f_call.name = 'cancel_appointment'
        f_call.args = {'appointment_id': '1', 'reason': 'test'}
        
        mock_response.candidates[0].content.parts[0].function_call = f_call
        mock_genai.return_value = mock_response
        
        mock_execute.return_value = {"id": "1", "status": "CANCELLED"}
        
        result = AIService.classify_and_extract("Cancel appointment 1 because of a conflict")
        
        mock_execute.assert_called_once_with('cancel_appointment', {'appointment_id': '1', 'reason': 'test'}, user=None, patient_token=None)
        assert result["status"] == "CANCELLED"

def test_classify_and_extract_fallback():
    with patch('app.services.ai_service.client.models.generate_content') as mock_genai:
        
        # 1. Mock first response (no function call)
        mock_response_1 = MagicMock()
        mock_response_1.candidates = [MagicMock()]
        mock_response_1.candidates[0].content.parts = [MagicMock()]
        mock_response_1.candidates[0].content.parts[0].function_call = None
        
        # 2. Mock second response (intent classification)
        mock_response_2 = MagicMock()
        mock_response_2.text = '{"intent": "OTHER"}'
        
        # First call returns no tool, second returns intent
        mock_genai.side_effect = [mock_response_1, mock_response_2]
        
        result = AIService.classify_and_extract("Hello")
        
        assert result["intent"] == "OTHER"

# Error handling tests for AIService.classify_and_extract
def test_classify_and_extract_api_error():
    with patch('app.services.ai_service.client.models.generate_content') as mock_genai:
        from google.genai.errors import APIError
        # APIError constructor signature: code: int, response_json: Any, response=None
        mock_genai.side_effect = APIError(code=500, response_json={})
        
        with pytest.raises(Exception, match="AI Service Failure: API Error"):
            AIService.classify_and_extract("Test input")

def test_classify_and_extract_general_exception():
    with patch('app.services.ai_service.client.models.generate_content') as mock_genai:
        mock_genai.side_effect = Exception("Unexpected failure")
        
        with pytest.raises(Exception, match="AI Service Failure: Unexpected failure"):
            AIService.classify_and_extract("Test input")

def test_execute_tool_invalid_tool():
    with pytest.raises(Exception, match="Unknown tool"):
        AIService._execute_tool("invalid_tool", {})

# Rate limiting test
def test_rate_limiting():
    from app.utils_rate_limit import rate_limited, rate_limit_store
    
    # Mock a user object
    class MockUser:
        def __init__(self, user_id):
            self.id = user_id
    
    user = MockUser(user_id="test_user")
    
    # Clear rate limit store for this test
    rate_limit_store.clear()
    
    @rate_limited(limit_per_minute=2)
    def test_func(user=None):
        return "success"
    
    # First two calls should succeed
    assert test_func(user=user) == "success"
    assert test_func(user=user) == "success"
    
    # Third call should raise exception
    with pytest.raises(Exception, match="Rate limit exceeded"):
        test_func(user=user)

# --- Authorization Tests ---
def test_get_appointment_by_id_unauthorized(app):
    from app.services.appointment_service import AppointmentStateService
    from app.exceptions import ForbiddenError
    
    with app.app_context():
        # Setup: Create appointment
        patient = Patient(name="John Doe", dob=datetime(1990, 1, 1), contact_info="555-555-5555")
        practitioner = Practitioner.query.filter_by(name="Dr. Test").first()
        db.session.add(patient)
        db.session.commit()
        
        appointment = Appointment(
            patient_id=patient.id,
            practitioner_id=practitioner.id,
            start_time=datetime.now(),
            end_time=datetime.now() + timedelta(hours=1),
            status="SCHEDULED",
            secure_token="token-123"
        )
        db.session.add(appointment)
        db.session.commit()
        apt_id = appointment.id
        
        # Test: Unauthorized user (no user) should raise ForbiddenError now
        # Previously user=None returned appointment.
        with pytest.raises(ForbiddenError):
            AppointmentStateService.get_appointment_by_id(apt_id=apt_id, user=None)

def test_cancel_appointment_by_practitioner(app):
    from app.services.appointment_service import AppointmentStateService
    
    with app.app_context():
        # Setup: Create practitioner and appointment
        practitioner = Practitioner.query.filter_by(name="Dr. Test").first()
        patient = Patient(name="John Doe", dob=datetime(1990, 1, 1), contact_info="555-555-5555")
        db.session.add(patient)
        db.session.commit()
        
        appointment = Appointment(
            patient_id=patient.id,
            practitioner_id=practitioner.id,
            start_time=datetime.now() + timedelta(days=1),
            end_time=datetime.now() + timedelta(days=1, hours=1),
            status="SCHEDULED",
            secure_token="token-123"
        )
        db.session.add(appointment)
        db.session.commit()
        
        # Create practitioner user
        from app.models import User
        practitioner_user = User.query.filter_by(username="dr_test").first()
        practitioner_user.practitioner = practitioner
        
        # Act
        result = AppointmentStateService.cancel_appointment(
            appointment_id=appointment.id,
            user=practitioner_user,
            reason="Practitioner emergency"
        )
        
        # Assert
        assert result["status"] == "CANCELLED"
