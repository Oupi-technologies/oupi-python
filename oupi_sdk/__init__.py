"""
OUPI SDK for Python
Unified access to 40+ AI models through one European-hosted API.

Usage:
    from oupi_sdk import OupiClient

    client = OupiClient("your-api-token")
    
    # Chat completion (OpenAI-compatible)
    response = client.chat.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": "Hello!"}]
    )
    print(response.choices[0].message.content)
"""

from .client import OupiClient
from .exceptions import (
    OupiError,
    OupiAPIError,
    OupiAuthError,
    OupiRateLimitError,
    OupiCreditsError,
    OupiConnectionError,
    OupiStreamError,
)
from .models import (
    ChatCompletion,
    ChatCompletionChunk,
    Message,
    Model,
    Usage,
    ImageResult,
    Document,
    Template,
    WorkflowRun,
)

__version__ = "1.0.0"
__all__ = [
    "OupiClient",
    "OupiError",
    "OupiAPIError",
    "OupiAuthError",
    "OupiRateLimitError",
    "OupiCreditsError",
    "OupiConnectionError",
    "OupiStreamError",
    "ChatCompletion",
    "ChatCompletionChunk",
    "Message",
    "Model",
    "Usage",
    "ImageResult",
    "Document",
    "Template",
    "WorkflowRun",
]
