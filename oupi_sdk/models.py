"""OUPI SDK Data Models."""

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any


# ═══════════════════════════════════════════════════════
# CHAT
# ═══════════════════════════════════════════════════════

@dataclass
class Message:
    role: str
    content: str

    def to_dict(self) -> dict:
        return {"role": self.role, "content": self.content}

    @classmethod
    def from_dict(cls, data: dict) -> "Message":
        return cls(role=data.get("role", ""), content=data.get("content", ""))


@dataclass
class Choice:
    index: int
    message: Message
    finish_reason: Optional[str] = None

    @classmethod
    def from_dict(cls, data: dict) -> "Choice":
        return cls(
            index=data.get("index", 0),
            message=Message.from_dict(data.get("message", {})),
            finish_reason=data.get("finish_reason"),
        )


@dataclass
class TokenUsage:
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0

    @classmethod
    def from_dict(cls, data: dict) -> "TokenUsage":
        return cls(
            prompt_tokens=data.get("prompt_tokens", 0),
            completion_tokens=data.get("completion_tokens", 0),
            total_tokens=data.get("total_tokens", 0),
        )


@dataclass
class ChatCompletion:
    id: str
    model: str
    choices: List[Choice]
    usage: Optional[TokenUsage] = None
    created: Optional[int] = None

    @classmethod
    def from_dict(cls, data: dict) -> "ChatCompletion":
        return cls(
            id=data.get("id", ""),
            model=data.get("model", ""),
            choices=[Choice.from_dict(c) for c in data.get("choices", [])],
            usage=TokenUsage.from_dict(data["usage"]) if "usage" in data else None,
            created=data.get("created"),
        )


@dataclass
class DeltaMessage:
    role: Optional[str] = None
    content: Optional[str] = None

    @classmethod
    def from_dict(cls, data: dict) -> "DeltaMessage":
        return cls(role=data.get("role"), content=data.get("content"))


@dataclass
class StreamChoice:
    index: int
    delta: DeltaMessage
    finish_reason: Optional[str] = None

    @classmethod
    def from_dict(cls, data: dict) -> "StreamChoice":
        return cls(
            index=data.get("index", 0),
            delta=DeltaMessage.from_dict(data.get("delta", {})),
            finish_reason=data.get("finish_reason"),
        )


@dataclass
class ChatCompletionChunk:
    id: str
    model: str
    choices: List[StreamChoice]
    created: Optional[int] = None

    @classmethod
    def from_dict(cls, data: dict) -> "ChatCompletionChunk":
        return cls(
            id=data.get("id", ""),
            model=data.get("model", ""),
            choices=[StreamChoice.from_dict(c) for c in data.get("choices", [])],
            created=data.get("created"),
        )


# ═══════════════════════════════════════════════════════
# MODELS & ACCOUNT
# ═══════════════════════════════════════════════════════

@dataclass
class Model:
    id: str
    name: str
    engine: str
    is_active: bool = True
    capabilities: List[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict) -> "Model":
        return cls(
            id=data.get("id", ""),
            name=data.get("name", ""),
            engine=data.get("engine", ""),
            is_active=data.get("is_active", True),
            capabilities=data.get("capabilities", []),
        )


@dataclass
class Usage:
    words_used: int = 0
    words_limit: int = 0
    images_used: int = 0
    images_limit: int = 0
    credits_used: float = 0
    credits_remaining: float = 0

    @classmethod
    def from_dict(cls, data: dict) -> "Usage":
        return cls(
            words_used=data.get("words_used", 0),
            words_limit=data.get("words_limit", 0),
            images_used=data.get("images_used", 0),
            images_limit=data.get("images_limit", 0),
            credits_used=data.get("credits_used", 0),
            credits_remaining=data.get("credits_remaining", 0),
        )


# ═══════════════════════════════════════════════════════
# IMAGES
# ═══════════════════════════════════════════════════════

@dataclass
class ImageResult:
    url: str
    revised_prompt: Optional[str] = None
    model: Optional[str] = None

    @classmethod
    def from_dict(cls, data: dict) -> "ImageResult":
        return cls(
            url=data.get("url", ""),
            revised_prompt=data.get("revised_prompt"),
            model=data.get("model"),
        )


# ═══════════════════════════════════════════════════════
# DOCUMENTS
# ═══════════════════════════════════════════════════════

@dataclass
class Document:
    id: str
    title: str
    content: str = ""
    template: Optional[str] = None
    created_at: Optional[str] = None

    @classmethod
    def from_dict(cls, data: dict) -> "Document":
        return cls(
            id=str(data.get("id", "")),
            title=data.get("title", ""),
            content=data.get("content", ""),
            template=data.get("template"),
            created_at=data.get("created_at"),
        )


# ═══════════════════════════════════════════════════════
# WRITER
# ═══════════════════════════════════════════════════════

@dataclass
class Template:
    id: str
    slug: str
    title: str
    description: str = ""
    category: Optional[str] = None
    fields: List[Dict[str, Any]] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict) -> "Template":
        return cls(
            id=str(data.get("id", "")),
            slug=data.get("slug", ""),
            title=data.get("title", ""),
            description=data.get("description", ""),
            category=data.get("category"),
            fields=data.get("fields", []),
        )


# ═══════════════════════════════════════════════════════
# WORKFLOWS
# ═══════════════════════════════════════════════════════

@dataclass
class WorkflowRun:
    id: str
    workflow_id: str
    status: str
    output: Optional[str] = None
    started_at: Optional[str] = None
    completed_at: Optional[str] = None

    @classmethod
    def from_dict(cls, data: dict) -> "WorkflowRun":
        return cls(
            id=str(data.get("id", "")),
            workflow_id=str(data.get("workflow_id", "")),
            status=data.get("status", ""),
            output=data.get("output"),
            started_at=data.get("started_at"),
            completed_at=data.get("completed_at"),
        )


# ═══════════════════════════════════════════════════════
# RAG
# ═══════════════════════════════════════════════════════

@dataclass
class KnowledgeBase:
    id: str
    name: str
    document_count: int = 0
    status: Optional[str] = None

    @classmethod
    def from_dict(cls, data: dict) -> "KnowledgeBase":
        return cls(
            id=str(data.get("id", "")),
            name=data.get("name", ""),
            document_count=data.get("document_count", 0),
            status=data.get("status"),
        )


@dataclass
class SearchResult:
    content: str
    score: float
    document_id: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None

    @classmethod
    def from_dict(cls, data: dict) -> "SearchResult":
        return cls(
            content=data.get("content", ""),
            score=data.get("score", 0.0),
            document_id=data.get("document_id"),
            metadata=data.get("metadata"),
        )
