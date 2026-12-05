"""Version-checked dog Re-ID retrieval; no inference or identity decision.

The caller must supply verified dog crops, real model embeddings and a gallery
snapshot. This module never writes to a database or authorizes intake.
"""
from dataclasses import dataclass
import math
from typing import Iterable, Sequence


@dataclass(frozen=True)
class EmbeddingSpec:
    model_version: str
    preprocess_version: str
    dimension: int

    def __post_init__(self):
        if (not isinstance(self.model_version, str) or not self.model_version.strip()
                or not isinstance(self.preprocess_version, str) or not self.preprocess_version.strip()
                or type(self.dimension) is not int or self.dimension < 1):
            raise ValueError('Invalid embedding spec')


@dataclass(frozen=True)
class DogEmbedding:
    animal_id: int
    image_id: int
    spec: EmbeddingSpec
    vector: Sequence[float]


@dataclass(frozen=True)
class Candidate:
    animal_id: int
    similarity: float
    image_id: int


def normalize(vector: Sequence[float], spec: EmbeddingSpec) -> tuple[float, ...]:
    if len(vector) != spec.dimension or any(isinstance(x, (bool, str, bytes)) for x in vector):
        raise ValueError('Invalid embedding dimension or values')
    values = tuple(float(x) for x in vector)
    if not all(math.isfinite(x) for x in values):
        raise ValueError('Non-finite embedding')
    scale = max(abs(x) for x in values)
    if scale == 0:
        raise ValueError('Zero embedding')
    scaled = tuple(x / scale for x in values)
    norm = math.hypot(*scaled)
    return tuple(x / norm for x in scaled)


def retrieve_candidates(queries: Sequence[Sequence[float]], gallery: Iterable[DogEmbedding],
                        spec: EmbeddingSpec, *, top_k: int = 5,
                        aggregation: str = 'max') -> list[Candidate]:
    """Compare normalized vectors and return unique animal IDs.

    max: max across all query/gallery photo pairs.
    mean: mean over queries of each query's best gallery-photo similarity.
    An empty gallery means no candidates, NOT proof of a new dog. No threshold
    is assumed; choose aggregation and thresholds on independent validation.
    Gallery must contain one compatible model/preprocessing version only.
    """
    if type(top_k) is not int or top_k < 1 or not queries:
        raise ValueError('Positive top_k and at least one query required')
    if aggregation not in ('max', 'mean'):
        raise ValueError('Unknown aggregation')
    normalized_queries = [normalize(q, spec) for q in queries]
    best: dict[int, list[tuple[float, int]]] = {}
    seen = set()
    for row in gallery:
        if row.spec != spec:
            raise ValueError('Incompatible gallery embedding version')
        if (type(row.animal_id) is not int or row.animal_id < 1
                or type(row.image_id) is not int or row.image_id < 1
                or row.image_id in seen):
            raise ValueError('Invalid animal/image ID or duplicate gallery image')
        seen.add(row.image_id)
        vector = normalize(row.vector, spec)
        scores = [(max(-1.0, min(1.0, math.fsum(a*b for a, b in zip(q, vector)))),
                   row.image_id) for q in normalized_queries]
        if row.animal_id not in best:
            best[row.animal_id] = scores
        else:
            best[row.animal_id] = [max(old, new, key=lambda p: (p[0], -p[1]))
                                   for old, new in zip(best[row.animal_id], scores)]
    candidates = []
    for animal_id, scores in best.items():
        score, image_id = max(scores, key=lambda p: (p[0], -p[1]))
        if aggregation == 'mean':
            score = math.fsum(p[0] for p in scores) / len(scores)
        candidates.append(Candidate(animal_id, score, image_id))
    return sorted(candidates, key=lambda c: (-c.similarity, c.animal_id))[:top_k]
