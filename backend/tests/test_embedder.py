import hashlib

import numpy as np

from app.dna import embedder


class FakeResponse:
    def __init__(self, data):
        self.data = data


class FakeQuery:
    def __init__(self, rows):
        self.rows = rows
        self.upserted = []

    def select(self, *_): return self
    def in_(self, *_): return self
    def execute(self): return FakeResponse(self.rows)
    def upsert(self, rows, **_):
        self.upserted.extend(rows)
        return self


class FakeSupabase:
    def __init__(self, rows):
        self.query = FakeQuery(rows)
    def table(self, _): return self.query


class FakeModel:
    def __init__(self): self.batch_lengths = []
    def encode(self, texts, batch_size, normalize_embeddings):
        self.batch_lengths.append(len(texts))
        assert len(texts) <= batch_size
        return np.array([[float(len(text)), 1.0] for text in texts])


def test_embedding_cache_reuses_same_text_and_recomputes_changed_and_new(monkeypatch):
    texts = {"old": "same content", "changed": "new content", "new": "first content"}
    old_hash = hashlib.sha256(b"same content").hexdigest()
    stale_hash = hashlib.sha256(b"old content").hexdigest()
    fake_db = FakeSupabase([
        {"video_id": "old", "embedding": [1.0, 0.0], "embedding_model": f"{embedder.MODEL_NAME}:{old_hash}"},
        {"video_id": "changed", "embedding": [0.0, 1.0], "embedding_model": f"{embedder.MODEL_NAME}:{stale_hash}"},
    ])
    fake_model = FakeModel()
    monkeypatch.setattr(embedder, "supabase", fake_db)
    monkeypatch.setattr(embedder, "get_embedding_model", lambda _: fake_model)
    stats = {}

    result = embedder.encode_and_cache_videos(
        [{"id": video_id} for video_id in texts], texts, batch_size=1, stats=stats
    )

    assert set(result) == set(texts)
    assert stats["reused"] == 1
    assert stats["recomputed"] == 2
    assert fake_model.batch_lengths == [1, 1]
    assert len(fake_db.query.upserted) == 2
