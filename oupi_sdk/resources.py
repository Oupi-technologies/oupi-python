"""OUPI SDK - API Resource classes."""

from typing import Any, Dict, Generator, List, Optional
from .http import HttpClient
from .models import (
    ChatCompletion,
    ChatCompletionChunk,
    Document,
    ImageResult,
    KnowledgeBase,
    Model,
    SearchResult,
    Template,
    Usage,
    WorkflowRun,
)


class ChatResource:
    """AI Chat - Conversations with 40+ models."""

    def __init__(self, http: HttpClient):
        self._http = http

    def create(
        self,
        model: str,
        messages: List[Dict[str, str]],
        stream: bool = False,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        system: Optional[str] = None,
        **kwargs,
    ):
        """Create a chat completion. OpenAI-compatible.

        Args:
            model: Model ID (e.g., "gpt-4o-mini", "claude-sonnet-4-5-20250929", "gemini-2.0-flash")
            messages: List of {"role": "user"|"assistant"|"system", "content": "..."}
            stream: If True, returns a generator yielding text chunks
            temperature: Sampling temperature (0.0 - 2.0)
            max_tokens: Maximum tokens in response
            system: System prompt (prepended to messages)

        Returns:
            ChatCompletion or Generator[str] if stream=True
        """
        payload: Dict[str, Any] = {
            "model": model,
            "messages": messages,
            "stream": stream,
        }
        if temperature is not None:
            payload["temperature"] = temperature
        if max_tokens is not None:
            payload["max_tokens"] = max_tokens
        if system:
            payload["messages"] = [{"role": "system", "content": system}] + messages
        payload.update(kwargs)

        if stream:
            return self._http.stream("/ai/chat", payload)

        response = self._http.post("/ai/chat", payload)
        return ChatCompletion.from_dict(response)

    def new_conversation(self, category_id: str = "1") -> Dict:
        """Create a new OUPI conversation (native format)."""
        return self._http.post("/aichat/new-chat", {"category_id": category_id})

    def send_message(self, conver_id: str, prompt: str, category_id: str = "1", **kwargs) -> Dict:
        """Send message in an existing conversation (native format)."""
        return self._http.post("/aichat/chat/chat-send", {
            "conver_id": conver_id,
            "prompt": prompt,
            "category_id": category_id,
            **kwargs,
        })

    def recent(self) -> List[Dict]:
        """Get recent conversations."""
        data = self._http.get("/aichat/recent-chats")
        return data.get("chats", data if isinstance(data, list) else [])

    def history(self, category_slug: str) -> List[Dict]:
        """Get conversation history by category."""
        data = self._http.get(f"/aichat/history/{category_slug}")
        return data.get("conversations", data if isinstance(data, list) else [])

    def delete_conversation(self, conver_id: str) -> Dict:
        """Delete a conversation."""
        return self._http.delete("/aichat/history", {"conver_id": conver_id})

    def rename_conversation(self, conver_id: str, title: str) -> Dict:
        """Rename a conversation."""
        return self._http.patch("/aichat/history", {"conver_id": conver_id, "title": title})


class WriterResource:
    """AI Writer - Content generation with 30+ templates."""

    def __init__(self, http: HttpClient):
        self._http = http

    def templates(self) -> List[Template]:
        """List all available templates."""
        data = self._http.get("/aiwriter/openai-list")
        items = data if isinstance(data, list) else data.get("data", [])
        return [Template.from_dict(t) for t in items]

    def template(self, slug: str) -> Template:
        """Get template details and input fields."""
        data = self._http.get(f"/aiwriter/generator/{slug}")
        return Template.from_dict(data)

    def generate(
        self,
        template_slug: str,
        fields: Dict[str, str],
        model: Optional[str] = None,
        language: str = "fr",
        creativity: float = 0.7,
        max_tokens: int = 2000,
        stream: bool = False,
        **kwargs,
    ):
        """Generate content from a template.

        Args:
            template_slug: Template identifier (e.g., "blog-post", "product-description")
            fields: Template field values {"title": "...", "description": "..."}
            model: Override default model
            language: Output language (default: "fr")
            creativity: Temperature (0.0 - 1.0)
            max_tokens: Max output length
            stream: If True, returns SSE generator

        Returns:
            Dict with generated content, or Generator if stream=True
        """
        payload = {
            "openai_id": template_slug,
            "language": language,
            "maximum_length": max_tokens,
            "creativity": creativity,
            **fields,
            **kwargs,
        }
        if model:
            payload["model"] = model

        if stream:
            return self._http.stream("/aiwriter/generate-output", payload)

        return self._http.post("/aiwriter/generate", payload)

    def add_favorite(self, template_id: str) -> Dict:
        """Add a template to favorites."""
        return self._http.post("/aiwriter/favorite-openai-list-add", {"id": template_id})


class ImagesResource:
    """AI Image Generation - DALL-E, Stable Diffusion, Flux."""

    def __init__(self, http: HttpClient):
        self._http = http

    def models(self) -> List[Dict]:
        """List available image generation models."""
        data = self._http.get("/aiimage/versions")
        return data if isinstance(data, list) else data.get("data", [])

    def check_availability(self) -> Dict:
        """Check if a generation is currently in progress."""
        return self._http.get("/aiimage/check-availability")

    def generate(
        self,
        prompt: str,
        model: str = "dall-e-3",
        size: str = "1024x1024",
        quality: str = "standard",
        n: int = 1,
        negative_prompt: Optional[str] = None,
        **kwargs,
    ) -> List[ImageResult]:
        """Generate images from a text prompt.

        Args:
            prompt: Image description
            model: "dall-e-3", "dall-e-2", "stable-diffusion", "flux"
            size: "256x256", "512x512", "1024x1024", "1024x1792", "1792x1024"
            quality: "standard" or "hd" (DALL-E 3 only)
            n: Number of images (1-4)
            negative_prompt: What to avoid (Stable Diffusion only)

        Returns:
            List of ImageResult objects with URLs
        """
        payload = {
            "prompt": prompt,
            "model": model,
            "size": size,
            "quality": quality,
            "n": n,
            **kwargs,
        }
        if negative_prompt:
            payload["negative_prompt"] = negative_prompt

        data = self._http.post("/aiimage/generate-image", payload)
        images = data.get("data", data.get("images", [data] if "url" in data else []))
        return [ImageResult.from_dict(img) for img in images]


class DocumentsResource:
    """Document management - CRUD operations."""

    def __init__(self, http: HttpClient):
        self._http = http

    def list(self, page: int = 1) -> List[Document]:
        """List user documents."""
        data = self._http.get("/documents", params={"page": page})
        items = data.get("data", data if isinstance(data, list) else [])
        return [Document.from_dict(d) for d in items]

    def get(self, document_id: str) -> Document:
        """Get a specific document."""
        data = self._http.get(f"/documents/{document_id}")
        return Document.from_dict(data.get("data", data))

    def create(self, title: str, content: str, **kwargs) -> Document:
        """Create a new document."""
        data = self._http.post("/documents", {"title": title, "content": content, **kwargs})
        return Document.from_dict(data.get("data", data))

    def update(self, document_id: str, **kwargs) -> Document:
        """Update a document."""
        data = self._http.put(f"/documents/{document_id}", kwargs)
        return Document.from_dict(data.get("data", data))

    def delete(self, document_id: str) -> Dict:
        """Delete a document."""
        return self._http.delete(f"/documents/{document_id}")


class RAGResource:
    """RAG - Knowledge bases and semantic search."""

    def __init__(self, http: HttpClient):
        self._http = http

    def knowledge_bases(self) -> List[KnowledgeBase]:
        """List knowledge bases."""
        data = self._http.get("/rag/knowledge-bases")
        items = data.get("data", data if isinstance(data, list) else [])
        return [KnowledgeBase.from_dict(kb) for kb in items]

    def create_knowledge_base(self, name: str, **kwargs) -> KnowledgeBase:
        """Create a new knowledge base."""
        data = self._http.post("/rag/knowledge-bases", {"name": name, **kwargs})
        return KnowledgeBase.from_dict(data.get("data", data))

    def upload_document(self, kb_id: str, file_path: str, **kwargs) -> Dict:
        """Upload a document to a knowledge base.
        Note: For file uploads, use the web interface or multipart/form-data directly.
        """
        return self._http.post(f"/rag/knowledge-bases/{kb_id}/documents", {
            "file_path": file_path,
            **kwargs,
        })

    def search(self, kb_id: str, query: str, top_k: int = 5) -> List[SearchResult]:
        """Semantic search in a knowledge base."""
        data = self._http.post(f"/rag/knowledge-bases/{kb_id}/search", {
            "query": query,
            "top_k": top_k,
        })
        results = data.get("results", data if isinstance(data, list) else [])
        return [SearchResult.from_dict(r) for r in results]


class WorkflowsResource:
    """Workflows - Automated AI pipelines."""

    def __init__(self, http: HttpClient):
        self._http = http

    def list(self) -> List[Dict]:
        """List all workflows."""
        data = self._http.get("/workflows")
        return data.get("data", data if isinstance(data, list) else [])

    def get(self, workflow_id: str) -> Dict:
        """Get workflow details."""
        return self._http.get(f"/workflows/{workflow_id}")

    def create(self, name: str, steps: List[Dict], **kwargs) -> Dict:
        """Create a new workflow."""
        return self._http.post("/workflows", {"name": name, "steps": steps, **kwargs})

    def execute(self, workflow_id: str, inputs: Optional[Dict] = None) -> WorkflowRun:
        """Execute a workflow."""
        data = self._http.post(f"/workflows/{workflow_id}/execute", {"inputs": inputs or {}})
        return WorkflowRun.from_dict(data.get("data", data))

    def run_status(self, workflow_id: str, run_id: str) -> WorkflowRun:
        """Check workflow run status."""
        data = self._http.get(f"/workflows/{workflow_id}/runs/{run_id}")
        return WorkflowRun.from_dict(data.get("data", data))


class MCPResource:
    """MCP - Model Context Protocol servers and tools."""

    def __init__(self, http: HttpClient):
        self._http = http

    def servers(self) -> List[Dict]:
        """List configured MCP servers."""
        data = self._http.get("/mcp/servers")
        return data.get("data", data if isinstance(data, list) else [])

    def server_tools(self, server_id: str) -> List[Dict]:
        """List tools available on a server."""
        data = self._http.get(f"/mcp/servers/{server_id}/tools")
        return data.get("tools", data if isinstance(data, list) else [])

    def execute_tool(self, server_id: str, tool_name: str, arguments: Optional[Dict] = None) -> Dict:
        """Execute a tool on a server."""
        return self._http.post(f"/mcp/servers/{server_id}/tools/{tool_name}", {
            "arguments": arguments or {},
        })


class StudioResource:
    """OUPI Studio - Creative sessions."""

    def __init__(self, http: HttpClient):
        self._http = http

    def sessions(self) -> List[Dict]:
        """List studio sessions."""
        data = self._http.get("/studio/sessions")
        return data.get("data", data if isinstance(data, list) else [])

    def create_session(self, **kwargs) -> Dict:
        """Create a new studio session."""
        return self._http.post("/studio/sessions", kwargs)

    def status(self, session_id: str) -> Dict:
        """Get session status."""
        return self._http.get(f"/studio/sessions/{session_id}/status")


class SocialResource:
    """Social Media - Posts and campaigns."""

    def __init__(self, http: HttpClient):
        self._http = http

    def stats(self) -> Dict:
        """Get monthly social media stats."""
        return self._http.get("/social/stats/monthly")

    def create_post(self, data: Dict) -> Dict:
        """Create a social media post."""
        return self._http.post("/social/posts", data)

    def generate_campaign(self, topic: str, platforms: List[str] = None, count: int = 5) -> Dict:
        """Generate a social media campaign."""
        return self._http.post("/social/campaigns/generate", {
            "topic": topic,
            "platforms": platforms or [],
            "count": count,
        })


class AccountResource:
    """Account management - Profile, subscription, usage."""

    def __init__(self, http: HttpClient):
        self._http = http

    def me(self) -> Dict:
        """Get current user profile."""
        return self._http.get("/subscription/me")

    def usage(self) -> Usage:
        """Get current usage stats."""
        data = self._http.get("/subscription/usage")
        return Usage.from_dict(data)

    def credits(self) -> Dict:
        """Get credit balance."""
        return self._http.get("/subscription/billing/credits")

    def subscription(self) -> Dict:
        """Get current subscription details."""
        return self._http.get("/subscription/current")

    def models(self) -> List[Model]:
        """List all available AI models."""
        data = self._http.get("/models")
        items = data.get("data", data if isinstance(data, list) else [])
        return [Model.from_dict(m) for m in items]

    def app_settings(self) -> Dict:
        """Get app settings (safe, no secrets)."""
        return self._http.get("/settings/app")
