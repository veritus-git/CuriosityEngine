"""
CuriosityEngine - AI Layer.
Supports OpenAI, Anthropic, and Google Gemini APIs with structured JSON output and embeddings.
Includes automatic fallback model routing (e.g. 3.7 Flash -> 3.5 Flash Lite) on rate limits or errors.
"""

import os
import json
import math
import hashlib
import logging
import httpx
from typing import List, Dict, Any, Optional, AsyncIterator
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger("curiosity.ai")

PROVIDER = os.getenv("AI_PROVIDER", "gemini")
MODEL = os.getenv("AI_MODEL", "gemini-3.7-flash")
FALLBACK_MODEL = os.getenv("AI_FALLBACK_MODEL", "gemini-3.5-flash-lite")
CHAT_MODEL = os.getenv("AI_CHAT_MODEL", "").strip() or MODEL
CHAT_FALLBACK_MODEL = os.getenv("AI_CHAT_FALLBACK_MODEL", "").strip() or MODEL
API_KEY = os.getenv("AI_API_KEY", "")
BASE_URL = os.getenv("AI_BASE_URL", "").strip()
JSON_MODE = os.getenv("AI_JSON_MODE", "true").lower() in ("1", "true", "yes")

TIMEOUT = float(os.getenv("AI_TIMEOUT", "45.0"))

EMBEDDING_PROVIDER = os.getenv(
    "EMBEDDING_PROVIDER",
    "ollama" if os.getenv("OLLAMA_URL") else PROVIDER,
).lower().strip()
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434").rstrip("/")
OLLAMA_EMBEDDING_KEEP_ALIVE = os.getenv("OLLAMA_EMBEDDING_KEEP_ALIVE", "2m").strip()
EMBEDDING_MODEL = os.getenv(
    "AI_EMBEDDING_MODEL",
    "bge-m3" if EMBEDDING_PROVIDER == "ollama" else (
        "text-embedding-3-small" if EMBEDDING_PROVIDER == "openai" else "gemini-embedding-001"
    ),
).strip()
EMBEDDING_TIMEOUT = float(os.getenv("AI_EMBEDDING_TIMEOUT", "30.0"))
EMBEDDING_BATCH_TIMEOUT = float(os.getenv("AI_EMBEDDING_BATCH_TIMEOUT", "75.0"))


class AIError(Exception):
    """Raised when AI call fails."""
    pass


def sanitize_dashes(text: str) -> str:
    """Replace any em-dash, en-dash, figure dash, or horizontal bar with standard ASCII hyphen."""
    if not isinstance(text, str):
        return text
    return (
        text
        .replace("\u2014", "-")
        .replace("\u2013", "-")
        .replace("\u2012", "-")
        .replace("\u2015", "-")
    )


def sanitize_obj_dashes(obj: Any) -> Any:
    """Recursively sanitize long dashes from all string values in a parsed JSON object."""
    if isinstance(obj, str):
        return sanitize_dashes(obj)
    if isinstance(obj, list):
        return [sanitize_obj_dashes(item) for item in obj]
    if isinstance(obj, dict):
        return {k: sanitize_obj_dashes(v) for k, v in obj.items()}
    return obj


# ─── Cosine Similarity & Vector Math ───

def cosine_similarity(vec_a: List[float], vec_b: List[float]) -> float:
    """Calculate cosine similarity between two float vectors."""
    if not vec_a or not vec_b or len(vec_a) != len(vec_b):
        return 0.0
    dot = sum(a * b for a, b in zip(vec_a, vec_b))
    norm_a = math.sqrt(sum(a * a for a in vec_a))
    norm_b = math.sqrt(sum(b * b for b in vec_b))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


def fallback_semantic_vector(text: str, dim: int = 64) -> List[float]:
    """
    Deterministic pseudo-semantic embedding fallback when external embedding API is unavailable.
    Uses rolling hash buckets over normalized n-grams.
    """
    words = text.lower().replace(",", " ").replace(".", " ").split()
    vec = [0.0] * dim
    for i, w in enumerate(words):
        h = int(hashlib.sha256(w.encode("utf-8")).hexdigest(), 16)
        idx = h % dim
        vec[idx] += 1.0 / (1.0 + i * 0.1)
    norm = math.sqrt(sum(x * x for x in vec))
    if norm > 0:
        vec = [x / norm for x in vec]
    return vec


# ─── Embedding Generation ───

async def generate_embedding(text: str) -> List[float]:
    """Generate an embedding vector using EMBEDDING_PROVIDER (ollama/openai/gemini/fallback)."""
    if not text or not text.strip():
        return fallback_semantic_vector(text or "")

    emb_provider = EMBEDDING_PROVIDER
    try:
        if emb_provider == "fallback":
            return fallback_semantic_vector(text)

        if emb_provider == "ollama":
            async with httpx.AsyncClient(timeout=EMBEDDING_TIMEOUT) as client:
                resp = await client.post(
                    f"{OLLAMA_URL}/api/embed",
                    headers={"Content-Type": "application/json"},
                    json={
                        "model": EMBEDDING_MODEL,
                        "input": text[:2000],
                        "keep_alive": OLLAMA_EMBEDDING_KEEP_ALIVE,
                    },
                )
                if resp.status_code == 200:
                    data = resp.json()
                    embeddings = data.get("embeddings")
                    if embeddings and isinstance(embeddings[0], list) and embeddings[0]:
                        return embeddings[0]
            return fallback_semantic_vector(text)

        if not API_KEY:
            return fallback_semantic_vector(text)

        if emb_provider == "openai":
            base_url = (BASE_URL or "https://api.openai.com/v1").rstrip("/")
            async with httpx.AsyncClient(timeout=EMBEDDING_TIMEOUT) as client:
                resp = await client.post(
                    f"{base_url}/embeddings",
                    headers={
                        "Authorization": f"Bearer {API_KEY}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": EMBEDDING_MODEL,
                        "input": text[:2000],
                    },
                )
                if resp.status_code == 200:
                    return resp.json()["data"][0]["embedding"]
        elif emb_provider in ("gemini", "google"):
            base_url = (BASE_URL or "https://generativelanguage.googleapis.com/v1beta").rstrip("/")
            async with httpx.AsyncClient(timeout=EMBEDDING_TIMEOUT) as client:
                resp = await client.post(
                    f"{base_url}/models/{EMBEDDING_MODEL}:embedContent",
                    params={"key": API_KEY},
                    headers={"Content-Type": "application/json"},
                    json={
                        "content": {"parts": [{"text": text[:2000]}]},
                    },
                )
                if resp.status_code == 200:
                    data = resp.json()
                    values = data.get("embedding", {}).get("values")
                    if values:
                        return values
        return fallback_semantic_vector(text)
    except Exception as e:
        logger.debug(f"Embedding notice ({e}), using fallback semantic vector.")

    return fallback_semantic_vector(text)


async def generate_embeddings_batch(texts: List[str]) -> List[List[float]]:
    """
    Generate real semantic embeddings for a list of texts in ONE batched Ollama bge-m3 request.
    Falls back cleanly per-item to deterministic pseudo-vectors if Ollama is unavailable.
    """
    if not texts:
        return []

    cleaned = [(t or "").strip()[:2000] for t in texts]
    emb_provider = EMBEDDING_PROVIDER

    try:
        if emb_provider == "ollama":
            async with httpx.AsyncClient(timeout=EMBEDDING_BATCH_TIMEOUT) as client:
                resp = await client.post(
                    f"{OLLAMA_URL}/api/embed",
                    headers={"Content-Type": "application/json"},
                    json={
                        "model": EMBEDDING_MODEL,
                        "input": cleaned,
                        "keep_alive": OLLAMA_EMBEDDING_KEEP_ALIVE,
                    },
                )
                if resp.status_code == 200:
                    data = resp.json()
                    embeddings = data.get("embeddings")
                    if isinstance(embeddings, list) and len(embeddings) == len(cleaned):
                        return [
                            e if (isinstance(e, list) and len(e) >= 16) else fallback_semantic_vector(cleaned[idx])
                            for idx, e in enumerate(embeddings)
                        ]
    except Exception as e:
        logger.warning(f"Batch embedding notice ({e}), falling back to sequential/fallback vectors.")

    results: List[List[float]] = []
    for t in cleaned:
        results.append(await generate_embedding(t))
    return results


# ─── Chat Completion & JSON Structured Outputs with Fallback ───

async def generate_ai_json(system_prompt: str, user_prompt: str) -> dict:
    """
    Call configured AI provider and return parsed JSON object.
    Automatically tries the fallback model if the primary model hits rate limits or errors.
    """
    if not API_KEY:
        raise AIError("AI API key is not configured. Please set AI_API_KEY in your .env file.")

    provider = PROVIDER.lower().strip()
    primary_model = MODEL
    fallback_model = FALLBACK_MODEL

    try:
        return await _dispatch_provider_call(provider, primary_model, system_prompt, user_prompt)
    except Exception as primary_err:
        if fallback_model and fallback_model != primary_model:
            logger.warning(f"Primary model '{primary_model}' encountered error ({primary_err}). Automatically falling back to '{fallback_model}'...")
            try:
                return await _dispatch_provider_call(provider, fallback_model, system_prompt, user_prompt)
            except Exception as fb_err:
                logger.error(f"Fallback model '{fallback_model}' also failed: {fb_err}")
                raise AIError(f"AI call failed on both '{primary_model}' and '{fallback_model}': {fb_err}")
        raise primary_err


async def _dispatch_provider_call(provider: str, model_name: str, system_prompt: str, user_prompt: str) -> dict:
    try:
        if provider == "openai":
            return await _call_openai(system_prompt, user_prompt, model_name)
        elif provider == "anthropic":
            return await _call_anthropic(system_prompt, user_prompt, model_name)
        elif provider in ("gemini", "google"):
            return await _call_gemini(system_prompt, user_prompt, model_name)
        else:
            raise AIError(f"Unsupported AI provider: {provider}. Use 'gemini', 'openai', or 'anthropic'.")
    except httpx.TimeoutException:
        raise AIError(f"Model '{model_name}' timed out.")
    except httpx.ConnectError:
        raise AIError("Could not connect to the AI provider. Check internet connection.")


async def _call_openai(system_prompt: str, user_prompt: str, model_name: str) -> dict:
    base_url = (BASE_URL or "https://api.openai.com/v1").rstrip("/")
    payload: Dict[str, Any] = {
        "model": model_name,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": 0.7,
        "max_tokens": 4096,
    }
    if JSON_MODE:
        payload["response_format"] = {"type": "json_object"}

    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        response = await client.post(
            f"{base_url}/chat/completions",
            headers={
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json",
            },
            json=payload,
        )
        if response.status_code == 401:
            raise AIError("Invalid API key. Please check your AI_API_KEY.")
        if response.status_code == 429:
            detail = ""
            try:
                detail = response.json().get("error", {}).get("message", "")
            except Exception:
                pass
            raise AIError(detail or f"Rate limited on {model_name} (429).")
        if response.status_code != 200:
            logger.error(f"OpenAI-compatible error {response.status_code}: {response.text}")
            raise AIError(f"AI provider returned error {response.status_code}.")

        data = response.json()
        content = data["choices"][0]["message"]["content"].strip()
        return _parse_json_response(content)


async def _call_anthropic(system_prompt: str, user_prompt: str, model_name: str) -> dict:
    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        response = await client.post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "x-api-key": API_KEY,
                "Content-Type": "application/json",
                "anthropic-version": "2023-06-01",
            },
            json={
                "model": model_name,
                "max_tokens": 3072,
                "system": system_prompt,
                "messages": [
                    {"role": "user", "content": user_prompt},
                ],
                "temperature": 0.7,
            },
        )
        if response.status_code == 401:
            raise AIError("Invalid API key. Please check your AI_API_KEY.")
        if response.status_code == 429:
            raise AIError(f"Rate limited on {model_name} (429).")
        if response.status_code != 200:
            logger.error(f"Anthropic error {response.status_code}: {response.text}")
            raise AIError(f"AI provider returned error {response.status_code}.")

        data = response.json()
        content = data["content"][0]["text"].strip()
        return _parse_json_response(content)


async def _call_gemini(system_prompt: str, user_prompt: str, model_name: str) -> dict:
    base_url = os.getenv("AI_BASE_URL", "https://generativelanguage.googleapis.com/v1beta")

    async with httpx.AsyncClient(timeout=TIMEOUT) as client:
        response = await client.post(
            f"{base_url}/models/{model_name}:generateContent",
            params={"key": API_KEY},
            headers={"Content-Type": "application/json"},
            json={
                "contents": [
                    {
                        "role": "user",
                        "parts": [{"text": f"{system_prompt}\n\n{user_prompt}"}],
                    }
                ],
                "generationConfig": {
                    "temperature": 0.7,
                    "maxOutputTokens": 3072,
                    "responseMimeType": "application/json",
                },
            },
        )
        if response.status_code == 400:
            logger.error(f"Gemini API 400 for {model_name}: {response.text}")
            if "API_KEY_INVALID" in response.text:
                raise AIError("Invalid API key. Please check your AI_API_KEY.")
            raise AIError(f"Gemini request error on model '{model_name}'.")
        if response.status_code == 429:
            raise AIError(f"Rate limited on {model_name} (429).")
        if response.status_code != 200:
            logger.error(f"Gemini API {response.status_code} on {model_name}: {response.text}")
            raise AIError(f"AI provider returned error {response.status_code}.")

        data = response.json()
        try:
            content = data["candidates"][0]["content"]["parts"][0]["text"].strip()
        except (KeyError, IndexError):
            logger.error(f"Gemini format error on {model_name}: {json.dumps(data)[:500]}")
            raise AIError("AI returned unexpected format.")

        return _parse_json_response(content)


def _parse_json_response(content: str) -> dict:
    """Parse and clean JSON response with robust substring extraction."""
    clean = content.strip()
    if "```json" in clean:
        clean = clean.split("```json")[1].split("```")[0].strip()
    elif "```" in clean:
        clean = clean.split("```")[1].split("```")[0].strip()

    # 1. Direct parse attempt
    try:
        return sanitize_obj_dashes(json.loads(clean))
    except json.JSONDecodeError:
        pass

    # 2. Extract outermost { ... } block
    start = clean.find("{")
    end = clean.rfind("}")
    if start != -1 and end != -1 and end > start:
        candidate = clean[start:end+1].strip()
        try:
            return sanitize_obj_dashes(json.loads(candidate))
        except json.JSONDecodeError:
            pass

    logger.error(f"AI returned invalid JSON: {content[:500]}")
    raise AIError("AI returned an invalid JSON response. Please try again.")


def get_ai_status() -> dict:
    return {
        "configured": bool(API_KEY),
        "provider": PROVIDER,
        "model": MODEL,
        "fallback_model": FALLBACK_MODEL,
        "chat_model": CHAT_MODEL,
        "chat_fallback_model": CHAT_FALLBACK_MODEL,
        "base_url": BASE_URL or None,
        "embedding_provider": EMBEDDING_PROVIDER,
        "embedding_model": EMBEDDING_MODEL,
        "streaming": PROVIDER.lower().strip() == "openai",
    }


# ─── Streaming & Plain Text Chat (Built-in Rabbit-Hole Exploration) ───

async def stream_ai_chat(
    messages: List[Dict[str, str]],
    model_override: Optional[str] = None,
) -> AsyncIterator[str]:
    """
    Stream assistant text deltas for multi-turn built-in exploration chat.
    Uses OpenAI-compatible SSE streaming (agy-gateway) with automatic fallback model retry.
    """
    if not API_KEY:
        raise AIError("AI API key is not configured. Please set AI_API_KEY in your .env file.")

    provider = PROVIDER.lower().strip()
    primary_model = model_override or CHAT_MODEL

    if provider == "openai":
        models_to_try: List[str] = []
        for candidate in (primary_model, CHAT_FALLBACK_MODEL, MODEL, FALLBACK_MODEL):
            if candidate and candidate not in models_to_try:
                models_to_try.append(candidate)

        last_err: Optional[Exception] = None
        for idx, m in enumerate(models_to_try):
            emitted = False
            try:
                async for delta in _stream_openai_chat(messages, m):
                    emitted = True
                    yield delta
                return
            except Exception as e:
                last_err = e
                if emitted or idx == len(models_to_try) - 1:
                    raise AIError(str(e))
                logger.warning(f"Stream failed on '{m}' ({e}), falling back to '{models_to_try[idx + 1]}'")
        if last_err:
            raise AIError(str(last_err))
        return

    # Non-OpenAI fallback: run standard text completion and emit in one chunk
    system_prompt = "\n\n".join(m["content"] for m in messages if m.get("role") == "system")
    user_prompt = "\n\n".join(
        f"{m.get('role', 'user').upper()}: {m['content']}"
        for m in messages
        if m.get("role") != "system"
    )
    res = await generate_ai_json(
        system_prompt + '\nReturn JSON: {"reply": "..."}',
        user_prompt,
    )
    text = res.get("reply") or res.get("text") or ""
    if text:
        yield text


async def _stream_openai_chat(messages: List[Dict[str, str]], model_name: str) -> AsyncIterator[str]:
    base_url = (BASE_URL or "https://api.openai.com/v1").rstrip("/")
    payload: Dict[str, Any] = {
        "model": model_name,
        "messages": messages,
        "temperature": 0.75,
        "max_tokens": 3072,
        "stream": True,
    }
    stream_timeout = httpx.Timeout(connect=10.0, read=max(TIMEOUT, 90.0), write=15.0, pool=10.0)
    async with httpx.AsyncClient(timeout=stream_timeout) as client:
        async with client.stream(
            "POST",
            f"{base_url}/chat/completions",
            headers={
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json",
                "Accept": "text/event-stream",
            },
            json=payload,
        ) as response:
            if response.status_code == 401:
                raise AIError("Invalid API key. Please check your AI_API_KEY.")
            if response.status_code == 429:
                body = (await response.aread()).decode("utf-8", errors="replace")
                detail = ""
                try:
                    detail = json.loads(body).get("error", {}).get("message", "")
                except Exception:
                    pass
                raise AIError(detail or f"Rate limited on {model_name} (429).")
            if response.status_code != 200:
                body = (await response.aread()).decode("utf-8", errors="replace")
                logger.error(f"OpenAI stream error {response.status_code}: {body[:300]}")
                raise AIError(f"AI provider returned error {response.status_code}.")

            async for line in response.aiter_lines():
                if not line:
                    continue
                if not line.startswith("data:"):
                    continue
                data_str = line[5:].strip()
                if not data_str or data_str == "[DONE]":
                    break
                try:
                    chunk = json.loads(data_str)
                except json.JSONDecodeError:
                    continue
                if "error" in chunk:
                    msg = (chunk.get("error") or {}).get("message") or "Streaming error"
                    raise AIError(msg)
                choices = chunk.get("choices") or []
                if choices:
                    delta = (choices[0].get("delta") or {}).get("content")
                    if delta:
                        yield sanitize_dashes(delta)
