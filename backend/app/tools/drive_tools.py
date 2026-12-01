import json
import httpx
from langchain_core.tools import tool
import io
from pypdf import PdfReader
import os
import re
import unicodedata
from rapidfuzz import fuzz

from app.core.database import SessionLocal
from app.tools.calendar_tools import check_google_token

DRIVE_API_URL = "https://www.googleapis.com/drive/v3/files"
DRIVE_UPLOAD_URL = "https://www.googleapis.com/upload/drive/v3/files"
MAX_DOC_CHARS = 8000 # Protección para no saturar el contexto de Groq

STOPWORDS_VOZ = {
    "de", "del", "la", "el", "los", "las", "un", "una", "unos", "unas",
    "en", "mi", "mis", "por", "para", "con", "sobre",
    "archivo", "documento", "fichero", "pdf", "doc", "docs", "hoja",
    "barra", "guion", "bajo", "punto"
}

def _normalize_text(text: str, strip_extension: bool = False) -> str:
    """Normaliza cualquier texto o nombre de archivo para comparación difusa."""
    if strip_extension:
        text, _ = os.path.splitext(text)
    # 1. Separar CamelCase antes de pasar a minúsculas (InformeMedico -> Informe Medico)
    text = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", text)
    # 2. Quitar tildes
    nfkd = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in nfkd if not unicodedata.combining(c))
    # 3. Sustituir separadores por espacios y limpiar
    text = re.sub(r"[\-_/.]+", " ", text.lower())
    tokens = [t for t in text.split() if len(t) > 1 and t not in STOPWORDS_VOZ]
    return " ".join(tokens)

async def _fetch_drive_candidates(headers: dict, q: str, page_size: int = 50) -> list[dict]:
    params = {
        "q": q,
        "pageSize": page_size,
        "orderBy": "recency desc",
        "fields": "files(id, name, mimeType, modifiedTime)",
    }
    async with httpx.AsyncClient() as client:
        resp = await client.get(DRIVE_API_URL, headers=headers, params=params)
        if resp.status_code != 200:
            print(f"[DRIVE ERROR] {resp.status_code}: {resp.text}")
            return []
        return resp.json().get("files", [])
    
@tool
async def search_drive_files(query: str = "") -> str:
    """
    Busca archivos en Google Drive por nombre aproximado o lista los más recientes si query está vacío.
    Úsala SIEMPRE primero para obtener el file_id y el mimeType antes de intentar leer un documento.
    """
    with SessionLocal() as db:
            token = await check_google_token(db)
    if not token:
        return "AUTH_REQUIRED"
    
    headers = {"Authorization": f"Bearer {token}"}
    base_filter = "trashed = false and mimeType != 'application/vnd.google-apps.folder'"

    # Caso 1: El usuario pide archivos recientes sin filtro
    if not query.strip():
        files = await _fetch_drive_candidates(headers, base_filter, page_size=8)
        if not files:
            return "No tienes archivos recientes en Google Drive."
        return "\n".join(
            f"- Nombre: {f['name']} | ID: {f['id']} | Tipo: {f['mimeType']} | Modificado: {f['modifiedTime']}"
            for f in files
        )

    # Caso 2: Búsqueda por palabras clave con tolerancia a voz
    norm_query = _normalize_text(query)
    keywords = norm_query.split()

    candidates = []
    if keywords:
        # Fase 1: Búsqueda amplia con OR en Drive API
        or_clauses = [f"name contains '{w.replace(chr(39), '')}'" for w in keywords]
        q_broad = f"{base_filter} and ({' or '.join(or_clauses)})"
        candidates = await _fetch_drive_candidates(headers, q_broad, page_size=50)

    # Fase 2 (Fallback): Si Drive no encontró nada (ej. CamelCase o errata de voz),
    # traemos los 100 más recientes para buscar por similitud local
    if not candidates:
        candidates = await _fetch_drive_candidates(headers, base_filter, page_size=100)

    # Fase 3: Scoring difuso en Python
    scored = []
    for f in candidates:
        norm_name = _normalize_text(f["name"], strip_extension=True)
        if not norm_name:
            continue
        score = max(
            fuzz.token_set_ratio(norm_query, norm_name),
            fuzz.partial_ratio(norm_query, norm_name) * 0.9,  # Ligera penalización para evitar falsos positivos cortos
        )
        if score >= 60:
            scored.append((score, f))

    scored.sort(key=lambda x: x[0], reverse=True)
    top_files = [f for _, f in scored[:5]]

    if not top_files:
        return f"No se encontraron archivos en Google Drive parecidos a '{query}'."

    return "\n".join(
        f"- Nombre: {f['name']} | ID: {f['id']} | Tipo: {f['mimeType']} | Modificado: {f['modifiedTime']}"
        for f in top_files
    )

@tool
async def read_drive_document(file_id: str, mime_type: str) -> str:
    """
    Lee el contenido de texto de un archivo de Google Drive dado su file_id y mime_type.
    Soporta Google Docs nativos (application/vnd.google-apps.document), archivos PDF (application/pdf)
    y archivos de texto plano, Markdown o JSON.
    """
    with SessionLocal() as db:
        token = await check_google_token(db)
    if not token:
        return "AUTH_REQUIRED"
    headers = {"Authorization": f"Bearer {token}"}

    async with httpx.AsyncClient() as client:
        if mime_type == "application/vnd.google-apps.document":
            url = f"{DRIVE_API_URL}/{file_id}/export"
            resp = await client.get(url, headers=headers, params={"mimeType": "text/plain"})
            if resp.status_code != 200:
                return f"Error al leer el documento ({resp.status_code}): {resp.text}"
            texto = resp.text.strip()

        elif mime_type == "application/pdf":
            url = f"{DRIVE_API_URL}/{file_id}"
            resp = await client.get(url, headers=headers, params={"alt": "media"})
            if resp.status_code != 200:
                return f"Error al descargar el PDF ({resp.status_code}): {resp.text}"
            try:
                reader = PdfReader(io.BytesIO(resp.content))
                texto = "\n".join(page.extract_text() or "" for page in reader.pages).strip()
            except Exception as e:
                print(f"[PDF ERROR] {e}")
                return "No se pudo leer el PDF porque está dañado o protegido con contraseña."

        elif mime_type.startswith("text/") or mime_type == "application/json":
            url = f"{DRIVE_API_URL}/{file_id}"
            resp = await client.get(url, headers=headers, params={"alt": "media"})
            if resp.status_code != 200:
                return f"Error al leer el archivo ({resp.status_code}): {resp.text}"
            texto = resp.text.strip()

        else:
            return f"El tipo de archivo '{mime_type}' no es compatible para lectura directa."

    if not texto:
        return "El documento está vacío o es un PDF escaneado como imagen sin texto seleccionable."

    if len(texto) > MAX_DOC_CHARS:
        return texto[:MAX_DOC_CHARS] + "\n\n[... Contenido truncado por longitud ...]"
    return texto


@tool
async def create_drive_document(title: str, content: str) -> str:
    """
    Crea un nuevo documento de Google Docs en Google Drive con el título y contenido indicados.
    """
    with SessionLocal() as db:
        token = await check_google_token(db)
    if not token:
        return "AUTH_REQUIRED"
    
    boundary = "ev_drive_boundary_12345"

    metadata = {
        "name": title,
        "mimeType": "application/vnd.google-apps.document",
    }

    # Subida multipart: crea el archivo y Google lo convierte automáticamente a Google Doc
    body = (
        f"--{boundary}\r\n"
        f"Content-Type: application/json; charset=UTF-8\r\n\r\n"
        f"{json.dumps(metadata)}\r\n"
        f"--{boundary}\r\n"
        f"Content-Type: text/plain; charset=UTF-8\r\n\r\n"
        f"{content}\r\n"
        f"--{boundary}--"
    )

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": f"multipart/related; boundary={boundary}",
    }

    async with httpx.AsyncClient() as client:
        resp = await client.post(
            DRIVE_UPLOAD_URL,
            headers=headers,
            params={"uploadType": "multipart"},
            content=body.encode("utf-8"),
        )
        if resp.status_code not in (200, 201):
            return f"Error al crear el documento ({resp.status_code}): {resp.text}"

    data = resp.json()
    return f"Documento '{data.get('name')}' creado correctamente en Google Drive (ID: {data.get('id')})."

DRIVE_TOOLS = [search_drive_files, read_drive_document, create_drive_document]