from sqlalchemy.orm import Session
from langchain_text_splitters import RecursiveCharacterTextSplitter
from fastembed import TextEmbedding
from app.models.note_embedding import NoteEmbedding

class VectorPipelineService:
    def __init__(self, embedding_model: TextEmbedding):
        self.model = embedding_model
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=50,
            separators=["\n\n", "\n", ". ", " ", ""],
        )

    def ingest_note(self, db: Session, content: str, title: str | None = None) -> list[NoteEmbedding]:
        """Trocea el contenido, genera embeddings y los persiste en PostgreSQL."""
        chunks = self.splitter.split_text(content)
        
        vectors = list(self.model.embed(chunks))

        saved_notes = []
        for chunk_text, vector in zip(chunks, vectors):
            note_obj = NoteEmbedding(
                title=title,
                content=chunk_text,
                embedding=vector.tolist(),
            )
            db.add(note_obj)
            saved_notes.append(note_obj)

        db.commit()
        return saved_notes

    def semantic_search(
        self, db: Session, query: str, limit: int = 3, max_distance: float = 0.65
    ) -> list[NoteEmbedding]:
        """Busca los fragmentos más similares semánticamente usando distancia coseno."""
        query_vector = next(self.model.embed([query])).tolist()

        distance_expr = NoteEmbedding.embedding.cosine_distance(query_vector)
        results = (
            db.query(NoteEmbedding)
            .filter(distance_expr < max_distance)
            .order_by(distance_expr)
            .limit(limit)
            .all()
        )
        return results

_vector_service: VectorPipelineService | None = None

def init_vector_service(
    model_name: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
) -> VectorPipelineService:
    global _vector_service
    if _vector_service is None:
        model = TextEmbedding(model_name=model_name)
        _vector_service = VectorPipelineService(model)
    return _vector_service

def get_vector_service() -> VectorPipelineService:
    if _vector_service is None:
        return init_vector_service()
    return _vector_service