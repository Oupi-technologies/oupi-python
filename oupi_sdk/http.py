"""OUPI SDK - HTTP transport layer."""

import json
import time
from typing import Any, Dict, Generator, Optional
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode

from .exceptions import (
    OupiAPIError,
    OupiAuthError,
    OupiConnectionError,
    OupiCreditsError,
    OupiRateLimitError,
    OupiStreamError,
    OupiValidationError,
)


class HttpClient:
    """Low-level HTTP client with retry, error handling and SSE streaming."""

    DEFAULT_BASE_URL = "https://api.oupi.ai/v1"
    DEFAULT_TIMEOUT = 60
    MAX_RETRIES = 3
    RETRY_BACKOFF = 1.0

    def __init__(
        self,
        api_key: str,
        base_url: Optional[str] = None,
        timeout: int = DEFAULT_TIMEOUT,
        max_retries: int = MAX_RETRIES,
    ):
        if not api_key:
            raise OupiAuthError("API key is required. Get yours at https://app.oupi.ai/api-keys")

        self.api_key = api_key
        self.base_url = (base_url or self.DEFAULT_BASE_URL).rstrip("/")
        self.timeout = timeout
        self.max_retries = max_retries

    @property
    def _headers(self) -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "oupi-python/1.0.0",
        }

    def _handle_error(self, e: HTTPError) -> None:
        """Convert HTTP errors to typed exceptions."""
        try:
            body = json.loads(e.read().decode("utf-8"))
        except Exception:
            body = {}

        message = body.get("message", body.get("error", str(e)))

        if e.code == 401 or e.code == 403:
            raise OupiAuthError(message, response=body)
        elif e.code == 419:
            raise OupiCreditsError(message, response=body)
        elif e.code == 422:
            raise OupiValidationError(message, errors=body.get("errors", {}), response=body)
        elif e.code == 429:
            retry_after = e.headers.get("Retry-After")
            raise OupiRateLimitError(
                message,
                retry_after=float(retry_after) if retry_after else None,
                response=body,
            )
        else:
            raise OupiAPIError(message, status_code=e.code, response=body)

    def request(
        self,
        method: str,
        path: str,
        data: Optional[Dict[str, Any]] = None,
        params: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Make an HTTP request with automatic retry on 429/5xx."""
        url = f"{self.base_url}{path}"
        if params:
            url += "?" + urlencode({k: v for k, v in params.items() if v is not None})

        body = json.dumps(data).encode("utf-8") if data else None
        last_error = None

        for attempt in range(self.max_retries):
            try:
                req = Request(url, data=body, headers=self._headers, method=method)
                with urlopen(req, timeout=self.timeout) as resp:
                    raw = resp.read().decode("utf-8")
                    return json.loads(raw) if raw else {}

            except HTTPError as e:
                if e.code == 429 or e.code >= 500:
                    last_error = e
                    wait = self.RETRY_BACKOFF * (2 ** attempt)
                    if e.code == 429:
                        retry_after = e.headers.get("Retry-After")
                        if retry_after:
                            wait = float(retry_after)
                    time.sleep(wait)
                    continue
                self._handle_error(e)

            except URLError as e:
                raise OupiConnectionError(f"Connection error: {e.reason}")

        # All retries exhausted
        if last_error:
            self._handle_error(last_error)

    def get(self, path: str, params: Optional[Dict] = None) -> Dict:
        return self.request("GET", path, params=params)

    def post(self, path: str, data: Optional[Dict] = None) -> Dict:
        return self.request("POST", path, data=data)

    def put(self, path: str, data: Optional[Dict] = None) -> Dict:
        return self.request("PUT", path, data=data)

    def patch(self, path: str, data: Optional[Dict] = None) -> Dict:
        return self.request("PATCH", path, data=data)

    def delete(self, path: str, data: Optional[Dict] = None) -> Dict:
        return self.request("DELETE", path, data=data)

    def stream(self, path: str, data: Dict[str, Any]) -> Generator[str, None, None]:
        """SSE streaming request. Yields text chunks."""
        url = f"{self.base_url}{path}"
        body = json.dumps(data).encode("utf-8")

        headers = {**self._headers, "Accept": "text/event-stream"}
        req = Request(url, data=body, headers=headers, method="POST")

        try:
            resp = urlopen(req, timeout=self.timeout * 3)
            buffer = ""

            while True:
                chunk = resp.read(1)
                if not chunk:
                    break
                buffer += chunk.decode("utf-8", errors="replace")

                while "\n" in buffer:
                    line, buffer = buffer.split("\n", 1)
                    line = line.strip()

                    if not line:
                        continue
                    if line.startswith("data: "):
                        payload = line[6:]
                        if payload == "[DONE]":
                            return
                        try:
                            parsed = json.loads(payload)
                            # OpenAI-compatible format
                            if "choices" in parsed:
                                delta = parsed["choices"][0].get("delta", {})
                                content = delta.get("content", "")
                                if content:
                                    yield content
                            # OUPI native SSE format
                            elif "text" in parsed:
                                yield parsed["text"]
                            else:
                                yield payload
                        except json.JSONDecodeError:
                            yield payload
                    elif line.startswith("event: stop"):
                        return

            resp.close()

        except HTTPError as e:
            self._handle_error(e)
        except URLError as e:
            raise OupiConnectionError(f"Stream connection error: {e.reason}")
        except Exception as e:
            raise OupiStreamError(f"Streaming error: {str(e)}")
