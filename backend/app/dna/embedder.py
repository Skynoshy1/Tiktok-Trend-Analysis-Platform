import hashlib
import os
import time
from typing import Sequence

from sentence_transformers import SentenceTransformer

from app.core.supabase_client import supabase
from app.dna.taxonomy import NICHE_TAXONOMY
from app.schemas.contracts import Niche

MODEL_NAME = "BAAI/bge-m3"
DEFAULT_EMBEDDING_BATCH_SIZE = 4
_MODEL_CACHE: dict[str, SentenceTransformer] = {}
_TAXONOMY_EMB_CACHE: dict[Niche, dict[str, list[float]]] = {}


def get_embedding_model(model_name: str = MODEL_NAME) -> SentenceTransformer:
    """Keep embedding model warm in worker memory."""
    if model_name not in _MODEL_CACHE:
        _MODEL_CACHE[model_name] = SentenceTransformer(model_name)
    return _MODEL_CACHE[model_name]


def get_taxonomy_embeddings(
    niche: Niche,
    model_name: str = MODEL_NAME,
) -> dict[str, list[float]]:
    """Return cached taxonomy pillar embeddings for a niche."""
    if niche not in _TAXONOMY_EMB_CACHE:
        model = get_embedding_model(model_name)
        labels = list(NICHE_TAXONOMY[niche].keys())
        texts = [f"{lbl}: {', '.join(NICHE_TAXONOMY[niche][lbl])}" for lbl in labels]
        vecs = model.encode(texts, batch_size=8, normalize_embeddings=True)
        _TAXONOMY_EMB_CACHE[niche] = {lbl: vec.tolist() for lbl, vec in zip(labels, vecs)}
    return _TAXONOMY_EMB_CACHE[niche]


def encode_and_cache_videos(
    videos: Sequence[dict],
    fused_texts: dict[str, str],
    batch_size: int | None = None,
    model_name: str = MODEL_NAME,
    stats: dict | None = None,
) -> dict[str, list[float]]:
    """Return embeddings for videos, using Supabase cache and batch-upserting only new ones."""
    vid_ids = [v["id"] for v in videos]
    if not vid_ids:
        if stats is not None:
            stats.update({"batch_size": batch_size or DEFAULT_EMBEDDING_BATCH_SIZE, "reused": 0, "recomputed": 0, "elapsed_sec": 0.0})
        return {}
    started = time.perf_counter()

    existing_res = (
        supabase.table("video_features")
        .select("video_id, embedding, embedding_model")
        .in_("video_id", vid_ids)
        .execute()
    )
    effective_batch_size = max(1, batch_size or int(os.getenv("EMBEDDING_BATCH_SIZE", str(DEFAULT_EMBEDDING_BATCH_SIZE))))
    cached: dict[str, list[float]] = {}
    fingerprints = {
        video_id: hashlib.sha256(fused_texts[video_id].encode("utf-8")).hexdigest()
        for video_id in vid_ids if fused_texts.get(video_id)
    }
    for row in existing_res.data:
        expected_model_key = f"{model_name}:{fingerprints.get(row.get('video_id'), '')}"
        if row.get("embedding") is not None and row.get("embedding_model") == expected_model_key:
            emb = row["embedding"]
            if isinstance(emb, str):
                emb = [float(x) for x in emb.strip("[]").split(",")]
            cached[row["video_id"]] = emb

    to_encode = [v for v in videos if v["id"] not in cached and fused_texts.get(v["id"])]
    if to_encode:
        model = get_embedding_model(model_name)
        texts = [fused_texts[v["id"]] for v in to_encode]
        upsert_rows = []
        for offset in range(0, len(to_encode), effective_batch_size):
            batch_videos = to_encode[offset:offset + effective_batch_size]
            batch_texts = texts[offset:offset + effective_batch_size]
            batch_embeddings = model.encode(batch_texts, batch_size=effective_batch_size, normalize_embeddings=True)
            for video, emb in zip(batch_videos, batch_embeddings):
                vec = emb.tolist()
                cached[video["id"]] = vec
                upsert_rows.append({
                    "video_id": video["id"],
                    "embedding": vec,
                    "embedding_model": f"{model_name}:{fingerprints[video['id']]}",
                })
        supabase.table("video_features").upsert(upsert_rows, on_conflict="video_id").execute()

    if stats is not None:
        stats.update({
            "batch_size": effective_batch_size,
            "reused": len(cached) - len(to_encode),
            "recomputed": len(to_encode),
            "elapsed_sec": round(time.perf_counter() - started, 3),
        })

    return cached
