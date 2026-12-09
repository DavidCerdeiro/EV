from langchain_core.tools import tool
from pydantic import BaseModel, Field
from app.core.database import SessionLocal
from app.services.vector_service import get_vector_service


class SaveNoteInput(BaseModel):
    title: str = Field(
        description="Título breve y descriptivo de la nota (máximo 5-8 palabras)."
    )
    content: str = Field(
        description="Contenido completo de la nota conservando datos técnicos, comandos, nombres o cifras."
    )


class SearchNotesInput(BaseModel):
    query: str = Field(
        description="Consulta limpia y directa sobre el tema a buscar, sin muletillas conversacionales."
    )


@tool("save_note", args_schema=SaveNoteInput)
def save_note(title: str, content: str) -> str:
    """Guarda una nueva nota personal o apunte técnico en la base de datos vectorial para recordarlo en el futuro."""
    db = SessionLocal()
    try:
        service = get_vector_service()
        saved_chunks = service.ingest_note(db=db, content=content, title=title)
        return f"Nota guardada correctamente con el título '{title}' ({len(saved_chunks)} fragmento/s)."
    except Exception as e:
        db.rollback()
        return f"Error al guardar la nota: {str(e)}"
    finally:
        db.close()


@tool("search_notes", args_schema=SearchNotesInput)
def search_notes(query: str) -> str:
    """Busca notas o apuntes guardados previamente mediante búsqueda semántica (RAG)."""
    db = SessionLocal()
    try:
        service = get_vector_service()
        results = service.semantic_search(db=db, query=query, limit=3, max_distance=0.65)

        if not results:
            return "No se encontraron notas relevantes para esa consulta."

        formatted_notes = []
        for note in results:
            fecha = note.created_at.strftime("%Y-%m-%d") if note.created_at else "Fecha desconocida"
            titulo = note.title or "Sin título"
            formatted_notes.append(f"[{fecha}] {titulo}: {note.content}")

        return "\n---\n".join(formatted_notes)
    except Exception as e:
        return f"Error al buscar en las notas: {str(e)}"
    finally:
        db.close()


NOTE_TOOLS = [save_note, search_notes]