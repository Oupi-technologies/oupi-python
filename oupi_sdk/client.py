"""OUPI SDK - Main client."""

from typing import Optional
from .http import HttpClient
from .resources import (
    AccountResource,
    ChatResource,
    DocumentsResource,
    ImagesResource,
    MCPResource,
    RAGResource,
    SocialResource,
    StudioResource,
    WorkflowsResource,
    WriterResource,
)


class OupiClient:
    """OUPI API Client - Unified access to 40+ AI models.

    Usage:
        client = OupiClient("your-api-token")

        # OpenAI-compatible chat
        response = client.chat.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": "Hello!"}]
        )
        print(response.choices[0].message.content)

        # Streaming
        for chunk in client.chat.create(
            model="claude-sonnet-4-5-20250929",
            messages=[{"role": "user", "content": "Tell me a story"}],
            stream=True
        ):
            print(chunk, end="", flush=True)

        # Image generation
        images = client.images.generate("A cat in space", model="dall-e-3")
        print(images[0].url)

        # Content generation with templates
        result = client.writer.generate("blog-post", {"title": "AI Trends"})
    """

    def __init__(
        self,
        api_key: str,
        base_url: Optional[str] = None,
        timeout: int = 60,
        max_retries: int = 3,
    ):
        """Initialize the OUPI client.

        Args:
            api_key: Your OUPI API token (get it at https://app.oupi.ai/api-keys)
            base_url: API base URL (default: https://api.oupi.ai/v1)
            timeout: Request timeout in seconds (default: 60)
            max_retries: Max retry attempts for 429/5xx errors (default: 3)
        """
        self._http = HttpClient(
            api_key=api_key,
            base_url=base_url,
            timeout=timeout,
            max_retries=max_retries,
        )

        # Resource namespaces
        self.chat = ChatResource(self._http)
        self.writer = WriterResource(self._http)
        self.images = ImagesResource(self._http)
        self.documents = DocumentsResource(self._http)
        self.rag = RAGResource(self._http)
        self.workflows = WorkflowsResource(self._http)
        self.mcp = MCPResource(self._http)
        self.studio = StudioResource(self._http)
        self.social = SocialResource(self._http)
        self.account = AccountResource(self._http)

    def __repr__(self):
        return f"OupiClient(base_url='{self._http.base_url}')"

    # ═══════════════════════════════════════════════════════
    # OPENAI SDK COMPATIBILITY
    # ═══════════════════════════════════════════════════════

    @classmethod
    def from_openai_config(cls, api_key: str, **kwargs) -> "OupiClient":
        """Create client compatible with OpenAI SDK patterns.

        Usage:
            # Drop-in replacement for OpenAI
            client = OupiClient.from_openai_config("your-oupi-token")
            response = client.chat.create(model="gpt-4o", messages=[...])
        """
        return cls(api_key=api_key, **kwargs)
