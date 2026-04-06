import math


def cosine_similarity(vec1: list[float], vec2: list[float]) -> float:
    """Calculate cosine similarity between two vectors."""
    if not vec1 or not vec2:
        return 0.0

    dot_product = sum(a * b for a, b in zip(vec1, vec2))
    magnitude1 = math.sqrt(sum(a * a for a in vec1))
    magnitude2 = math.sqrt(sum(b * b for b in vec2))

    if magnitude1 == 0 or magnitude2 == 0:
        return 0.0

    return dot_product / (magnitude1 * magnitude2)


def find_similar_knowledge(
    query_embedding: list[float], knowledge_items: list, top_k: int = 5
) -> list:
    """Find the most similar knowledge items based on cosine similarity."""
    scored_items = []

    for item in knowledge_items:
        if item.embedding:
            similarity = cosine_similarity(query_embedding, item.embedding)
            scored_items.append((similarity, item))

    scored_items.sort(key=lambda x: x[0], reverse=True)
    return scored_items[:top_k]
