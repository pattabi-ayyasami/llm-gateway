import json
import time

import httpx
from typing import AsyncGenerator
from app.core.config import settings
from app.core.schemas import ChatCompletionRequest

class ProviderClient:
    def __init__(self):
        timeout = httpx.Timeout(
            connect=settings.connect_timeout_sec,
            read=settings.read_timeout_sec,
            write=5.0,
            pool=5.0,
        )
        limits = httpx.Limits(max_keepalive_connections=20, max_connections=100)
        self.client = httpx.AsyncClient(
            base_url=settings.ollama_base_url,
            timeout=timeout,
            limits=limits,
        )

    async def chat_completion(self, payload: dict) -> dict:
        resp = await self.client.post("/chat/completions", json=payload)
        resp.raise_for_status()
        return resp.json()

    async def stream_chat_completion1(self, payload: dict) -> AsyncGenerator[bytes, None]:
        async with self.client.stream("POST", "/chat/completions", json=payload) as resp:
            resp.raise_for_status()
            async for chunk in resp.aiter_bytes():
                yield chunk

    import json
    import time
    from typing import AsyncGenerator

    async def stream_chat_completion(
            self, payload: dict, request_id: str, tenant_id: str
    ) -> AsyncGenerator[bytes, None]:
        # Ask OpenAI-compatible provider (Ollama) to include token counts in final chunk
        payload["stream_options"] = {"include_usage": True}

        start_time = time.perf_counter()
        ttft_ms = None

        async with self.client.stream("POST", "/chat/completions", json=payload) as resp:
            resp.raise_for_status()
            async for line in resp.aiter_lines():
                if not line:
                    continue
                if ttft_ms is None:
                    ttft_ms = round((time.perf_counter() - start_time) * 1000, 2)

                if line == "data: [DONE]":
                    total_ms = round((time.perf_counter() - start_time) * 1000, 2)
                    meta = {
                        "gateway_meta": {
                            "request_id": request_id,
                            "tenant_id": tenant_id,
                            "routed_model": payload.get("model"),
                            "ttft_ms": ttft_ms,
                            "total_latency_ms": total_ms,
                        }
                    }
                    yield f"data: {json.dumps(meta)}\n\n".encode("utf-8")

                yield f"{line}\n\n".encode("utf-8")

    async def close(self):
        await self.client.aclose()
