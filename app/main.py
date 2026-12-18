
import os
from pathlib import Path

import httpx
import tiktoken
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"

# GPT-4.1 compatible tokenizer
tokenizer = tiktoken.get_encoding("o200k_base")

app = FastAPI(
    title="NLP Token Optimizer",
    description="Optimize prompts using NLP semantic compression.",
    version="1.0.0",
)

app.mount(
    "/static",
    StaticFiles(directory=str(FRONTEND_DIR)),
    name="static",
)


class OptimizeRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=20000)


class OptimizeResponse(BaseModel):
    optimized_prompt: str
    optimization_method: str
    status: str
    reason: str
    original_tokens: int
    optimized_tokens: int
    tokens_saved: int
    reduction_percent: float


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/health")
def health():
    return {"success": True, "status": "healthy"}


@app.post("/api/optimize", response_model=OptimizeResponse)
async def optimize_prompt(request: OptimizeRequest):

    webhook_url = os.getenv("N8N_WEBHOOK_URL")
    webhook_secret = os.getenv("N8N_WEBHOOK_SECRET")

    if not webhook_url:
        raise HTTPException(
            status_code=503,
            detail="Optimization workflow is not configured.",
        )

    headers = {}

    if webhook_secret:
        headers["X-Optimizer-Secret"] = webhook_secret

    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                webhook_url,
                json={"prompt": request.prompt},
                headers=headers,
            )

        response.raise_for_status()
        result = response.json()

        if isinstance(result, dict) and isinstance(result.get("output"), dict):
            result = result["output"]

        optimized_prompt = result.get("optimized_prompt")

        if not isinstance(optimized_prompt, str) or not optimized_prompt.strip():
            raise ValueError("The workflow returned an empty prompt.")

        method = result.get("optimization_method")
        status = result.get("status")
        reason = result.get("reason")

        if method != "nlp_semantic":
            raise ValueError("Unexpected optimization method.")

        if status not in ("optimized", "unchanged"):
            raise ValueError("Unexpected optimization status.")

        if not isinstance(reason, str):
            reason = "No additional explanation provided."

        # Count original and optimized tokens
        original_count = len(tokenizer.encode(request.prompt))
        optimized_count = len(tokenizer.encode(optimized_prompt))

        # Safety check: never return a longer prompt
        if optimized_count >= original_count:
            optimized_prompt = request.prompt
            optimized_count = original_count
            status = "unchanged"
            reason = (
                "No safe token reduction was achieved. "
                "The original prompt was preserved to prevent expansion."
            )

        tokens_saved = original_count - optimized_count

        reduction_percent = (
            round((tokens_saved / original_count) * 100, 2)
            if original_count > 0 else 0.0
        )

        return OptimizeResponse(
            optimized_prompt=optimized_prompt,
            optimization_method=method,
            status=status,
            reason=reason,
            original_tokens=original_count,
            optimized_tokens=optimized_count,
            tokens_saved=tokens_saved,
            reduction_percent=reduction_percent,
        )

    except httpx.TimeoutException:
        raise HTTPException(
            status_code=504,
            detail="Optimization workflow timed out.",
        )

    except httpx.HTTPStatusError:
        raise HTTPException(
            status_code=502,
            detail="Optimization workflow returned an error.",
        )

    except (httpx.RequestError, ValueError):
        raise HTTPException(
            status_code=502,
            detail="Could not process the optimization response.",
        )
