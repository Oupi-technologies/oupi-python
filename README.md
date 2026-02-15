# OUPI SDK for Python

<p align="center">
  <img src="https://oupi.ai/images/logo-dark.svg" alt="OUPI" width="120">
  <br>
  <strong>Unified access to 40+ AI models through one European-hosted API.</strong>
  <br>
  <a href="https://docs.oupi.ai">Documentation</a> · <a href="https://api.oupi.ai/docs">API Reference</a> · <a href="https://app.oupi.ai">Dashboard</a>
</p>

---

[![PyPI version](https://badge.fury.io/py/oupi-sdk.svg)](https://pypi.org/project/oupi-sdk/)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

## Why OUPI?

- **One API, 40+ models** — GPT-4o, Claude, Gemini, DeepSeek, Mistral, Llama… all through `api.oupi.ai`
- **OpenAI SDK compatible** — Switch from OpenAI to OUPI by changing one line
- **European-hosted** — GDPR-compliant, data stays in Europe
- **Unified billing** — One subscription, one credit system, all providers
- **Zero dependencies** — Uses Python stdlib only (no `requests` needed)

## Installation

```bash
pip install oupi-sdk
```

Or install from GitHub:

```bash
pip install git+https://github.com/oupi-tech/oupi-python.git
```

## Quick Start

```python
from oupi_sdk import OupiClient

client = OupiClient("your-api-token")

# Chat with any model
response = client.chat.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "What is the capital of France?"}]
)
print(response.choices[0].message.content)
```

## Features

### Chat Completions (OpenAI-compatible)

```python
# Standard completion
response = client.chat.create(
    model="claude-sonnet-4-5-20250929",
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "Explain quantum computing in simple terms."}
    ],
    temperature=0.7,
    max_tokens=1000,
)
print(response.choices[0].message.content)
```

### Streaming

```python
for chunk in client.chat.create(
    model="gemini-2.0-flash",
    messages=[{"role": "user", "content": "Write a short story about a robot."}],
    stream=True,
):
    print(chunk, end="", flush=True)
```

### Image Generation

```python
images = client.images.generate(
    prompt="A serene Japanese garden at sunset, watercolor style",
    model="dall-e-3",
    size="1024x1024",
    quality="hd",
)
print(images[0].url)
```

### AI Writer (Templates)

```python
# List available templates
templates = client.writer.templates()

# Generate content from a template
result = client.writer.generate(
    template_slug="blog-post",
    fields={"title": "The Future of AI", "keywords": "AI, technology, innovation"},
    language="en",
    creativity=0.8,
)
```

### RAG (Knowledge Bases)

```python
# Create a knowledge base
kb = client.rag.create_knowledge_base("My Project Docs")

# Search with semantic similarity
results = client.rag.search(kb_id="123", query="deployment process", top_k=5)
for r in results:
    print(f"Score: {r.score:.2f} — {r.content[:100]}")
```

### Workflows

```python
# Execute an automated AI pipeline
run = client.workflows.execute(
    workflow_id="wf_abc123",
    inputs={"topic": "machine learning", "format": "summary"}
)
print(f"Status: {run.status}")
```

### Account & Usage

```python
# Check credit balance
usage = client.account.usage()
print(f"Credits remaining: {usage.credits_remaining}")

# List available models
models = client.account.models()
for m in models:
    print(f"{m.name} ({m.engine})")
```

## OpenAI SDK Compatibility

Already using the OpenAI Python SDK? Just change the base URL:

```python
from openai import OpenAI

client = OpenAI(
    base_url="https://api.oupi.ai/v1",
    api_key="your-oupi-token",
)

# Everything else works exactly the same
response = client.chat.completions.create(
    model="gpt-4o",  # or "claude-sonnet-4-5-20250929", "gemini-2.0-flash", etc.
    messages=[{"role": "user", "content": "Hello!"}],
)
```

## Error Handling

```python
from oupi_sdk import OupiClient, OupiAuthError, OupiCreditsError, OupiRateLimitError

client = OupiClient("your-token")

try:
    response = client.chat.create(model="gpt-4o", messages=[...])
except OupiAuthError:
    print("Invalid token — check your API key")
except OupiCreditsError:
    print("Out of credits — upgrade at https://app.oupi.ai/pricing")
except OupiRateLimitError as e:
    print(f"Rate limited — retry after {e.retry_after}s")
```

All 429 and 5xx errors are automatically retried with exponential backoff (3 attempts by default).

## Supported Models

| Provider | Models |
|----------|--------|
| OpenAI | gpt-4o, gpt-4o-mini, o1, o3, gpt-5 |
| Anthropic | claude-sonnet-4-5, claude-opus-4-5, claude-haiku |
| Google | gemini-2.0-flash, gemini-2.5-pro |
| DeepSeek | deepseek-chat, deepseek-reasoner |
| xAI | grok-2, grok-3 |
| Meta | llama-3.3-70b |
| Mistral | mistral-large, codestral |

## Configuration

```python
client = OupiClient(
    api_key="your-token",
    base_url="https://api.oupi.ai/v1",  # default
    timeout=60,                          # seconds, default 60
    max_retries=3,                       # retry on 429/5xx, default 3
)
```

## Resources

- [OUPI Dashboard](https://app.oupi.ai) — Get your API token
- [API Documentation](https://docs.oupi.ai) — Full endpoint reference
- [Status Page](https://status.oupi.ai) — Service availability
- [Changelog](CHANGELOG.md) — SDK updates

## License

MIT — see [LICENSE](LICENSE) for details.

---

Built with ❤️ by [OUPI Technologies SAS](https://oupi.ai) — European AI Platform
