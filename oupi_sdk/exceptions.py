"""OUPI SDK Exceptions."""


class OupiError(Exception):
    """Base exception for all OUPI SDK errors."""

    def __init__(self, message: str, status_code: int = None, response: dict = None):
        self.message = message
        self.status_code = status_code
        self.response = response or {}
        super().__init__(self.message)


class OupiAPIError(OupiError):
    """API returned an error response (4xx/5xx)."""
    pass


class OupiAuthError(OupiError):
    """Authentication failed (401/403)."""

    def __init__(self, message: str = "Invalid or expired API token", **kwargs):
        super().__init__(message, status_code=401, **kwargs)


class OupiRateLimitError(OupiError):
    """Rate limit exceeded (429)."""

    def __init__(self, message: str = "Rate limit exceeded", retry_after: float = None, **kwargs):
        self.retry_after = retry_after
        super().__init__(message, status_code=429, **kwargs)


class OupiCreditsError(OupiError):
    """Insufficient credits (419)."""

    def __init__(self, message: str = "Insufficient credits. Please upgrade your plan.", **kwargs):
        super().__init__(message, status_code=419, **kwargs)


class OupiConnectionError(OupiError):
    """Network/connection error."""
    pass


class OupiStreamError(OupiError):
    """Error during SSE streaming."""
    pass


class OupiValidationError(OupiError):
    """Request validation failed (422)."""

    def __init__(self, message: str = "Validation error", errors: dict = None, **kwargs):
        self.errors = errors or {}
        super().__init__(message, status_code=422, **kwargs)
