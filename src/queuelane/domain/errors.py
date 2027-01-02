"""domain errors"""


class DomainError(Exception):
    """base error for domain rule violations"""


class JobNotFound(DomainError):
    """requested job does not exist"""


class InvalidJobType(DomainError):
    """job type is not supported"""


class InvalidQueue(DomainError):
    """queue name is not supported"""


class InvalidPayload(DomainError):
    """job payload does not match its type"""


class InvalidJobRequest(DomainError):
    """job options are outside the accepted limits"""


class PayloadTooLarge(DomainError):
    """job payload exceeds the size limit"""


class InvalidStateTransition(DomainError):
    """job cannot move from its current state to the requested state"""


class IdempotencyConflict(DomainError):
    """idempotency key was already used for a different request"""


class QueueUnavailable(DomainError):
    """task queue cannot accept the operation"""


class Unauthorized(DomainError):
    """caller is missing valid credentials"""


class RateLimited(DomainError):
    """caller exceeded the allowed request rate"""
