import hashlib
import requests
from django.conf import settings
from django.core.cache import cache


def generate_embedding(text: str) -> list[float] | None:
    """Generate embedding for text using Ollama with caching."""
    cache_key = f"embedding_{hashlib.md5(text.encode()).hexdigest()}"
    cached = cache.get(cache_key)
    if cached:
        return cached

    try:
        response = requests.post(
            f"{settings.OLLAMA_BASE_URL}/api/embeddings",
            json={
                "model": settings.OLLAMA_EMBEDDING_MODEL,
                "prompt": text,
            },
            timeout=60,
        )
        response.raise_for_status()
        embedding = response.json().get("embedding")
        if embedding:
            cache.set(cache_key, embedding, timeout=86400)
        return embedding
    except requests.RequestException as e:
        print(f"Error generating embedding: {e}")
        return None
