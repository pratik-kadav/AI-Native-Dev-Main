class HospitalDomainError(Exception):
    """Base class for all domain-level exceptions."""
    def __init__(self, message, user_message=None):
        super().__init__(message)
        self.message = message
        self.user_message = user_message or "An unexpected error occurred."

class NotFoundError(HospitalDomainError):
    pass

class ConflictError(HospitalDomainError):
    pass

class BookingConflictError(ConflictError):
    pass

class LockoutHorizonError(ConflictError):
    def __init__(self, message, user_message="Cancellation Failed."):
        super().__init__(message, user_message)

class ValidationError(HospitalDomainError):
    pass

class ForbiddenError(HospitalDomainError):
    pass

class AIServiceError(HospitalDomainError):
    pass
