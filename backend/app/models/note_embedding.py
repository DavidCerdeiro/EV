from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Text, DateTime, Index
from pgvector.sqlalchemy import Vector
from app.core.database import Base

class NoteEmbedding(Base):
    __tablename__ = "note_embedding"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=True)
    content = Column(Text, nullable=False)
    # 384 dimensiones para intfloat/multilingual-e5-small
    embedding = Column(Vector(384), nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    __table_args__ = (
        Index(
            "ix_note_embeddings_hnsw",
            "embedding",
            postgresql_using="hnsw",
            postgresql_with={"m": 16, "ef_construction": 64},
            postgresql_ops={"embedding": "vector_cosine_ops"},
        ),
    )