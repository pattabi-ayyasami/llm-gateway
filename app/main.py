import time
import uuid
from contextlib import asynccontextmanager
from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import StreamingResponse
from app.core.config import settings
from app.core.schemas import ChatCompletionRequest
from app.providers.ollama_client import ProviderClient

provider = ProviderClient()

@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    await provider.close()

app = FastAPI(title=settings.app_name, lifespan=lifespan)

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.post("/v1/chat/completions")
async def create_chat_completion(
    req: ChatCompletionRequest,
    x_tenant_id: str = Header(default="default-tenant"),
):
    request_id = str(uuid.uuid4())
    start_time = time.perf_counter()
    target_model = req.model or settings.primary_model

    payload = req.model_dump(exclude_none=True)
    payload["model"] = target_model

    try:
        # if req.stream:
        #     return StreamingResponse(
        #         provider.stream_chat_completion(payload),
        #         media_type="text/event-stream",
        #         headers={"X-Request-ID": request_id, "X-Tenant-ID": x_tenant_id},
        #     )

        if req.stream:
            return StreamingResponse(
                provider.stream_chat_completion(payload, request_id, x_tenant_id),
                media_type="text/event-stream",
                headers={"X-Request-ID": request_id, "X-Tenant-ID": x_tenant_id},
            )

        result = await provider.chat_completion(payload)
        latency_ms = round((time.perf_counter() - start_time) * 1000, 2)
        result["gateway_meta"] = {
            "request_id": request_id,
            "tenant_id": x_tenant_id,
            "routed_model": target_model,
            "latency_ms": latency_ms,
        }
        return result

    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Upstream provider failure: {exc}")
