import asyncio
import html
from datetime import datetime, timedelta
import httpx
from langchain_core.tools import tool
import base64
from email.message import EmailMessage

from app.core.config import settings
from app.core.database import SessionLocal
from app.tools.calendar_tools import check_google_token

GMAIL_BASE_URL = "https://gmail.googleapis.com/gmail/v1/users/me"


@tool
async def get_unread_emails_by_date(date: str) -> str:
    """
    Obtiene los correos electrónicos no leídos de una fecha concreta.
    Args:
        date: Fecha en formato YYYY-MM-DD (ejemplo: '2026-11-26').
    """
    with SessionLocal() as db:
            token = await check_google_token(db)
    if not token:
        return "AUTH_REQUIRED"
    
    try:
        target_date = datetime.strptime(date, "%Y-%m-%d")
    except ValueError:
        return f"Error: el formato de fecha '{date}' no es válido. Usa YYYY-MM-DD."

    next_date = target_date + timedelta(days=1)
    query = f"is:unread after:{target_date.strftime('%Y/%m/%d')} before:{next_date.strftime('%Y/%m/%d')}"

    headers = {"Authorization": f"Bearer {token}"}

    async with httpx.AsyncClient(timeout=15.0) as client:
        # 1. Listar los IDs de correos que cumplen el filtro
        list_resp = await client.get(
            f"{GMAIL_BASE_URL}/messages",
            headers=headers,
            params={"q": query, "maxResults": 5},
        )
        if list_resp.status_code == 403:
            return "Error de permisos: el token no tiene acceso a Gmail. Vuelve a iniciar sesión en /google/login."
        list_resp.raise_for_status()

        data = list_resp.json()
        messages = data.get("messages", [])
        if not messages:
            return f"No tienes correos sin leer del {date}."

        has_more = "nextPageToken" in data
        total_estimado = data.get("resultSizeEstimate", len(messages))

        # 2. Obtener metadatos de cada correo en paralelo
        async def fetch_metadata(msg_id: str) -> dict:
            resp = await client.get(
                f"{GMAIL_BASE_URL}/messages/{msg_id}",
                headers=headers,
                # Lista de tuplas para repetir el parámetro metadataHeaders en la URL
                params=[
                    ("format", "metadata"),
                    ("metadataHeaders", "From"),
                    ("metadataHeaders", "Subject"),
                    ("metadataHeaders", "Date"),
                ],
            )
            resp.raise_for_status()
            return resp.json()

        details = await asyncio.gather(*(fetch_metadata(m["id"]) for m in messages))

    # 3. Formatear una salida limpia para el LLM
    resultados = []
    for i, msg in enumerate(details, start=1):
        msg_headers = {
            h["name"].lower(): h["value"]
            for h in msg.get("payload", {}).get("headers", [])
        }
        remitente = msg_headers.get("from", "Desconocido")
        asunto = msg_headers.get("subject", "(Sin asunto)")
        snippet = html.unescape(msg.get("snippet", ""))

        resultados.append(
            f"{i}. [ID: {msg['id']}] De: {remitente} | Asunto: {asunto}\n"
            f"   Extracto: {snippet}"
        )

    if has_more:
        cabecera = (
            f"IMPORTANTE: Tienes MÁS de {len(resultados)} correos sin leer el {date} "
            f"(indica explícitamente al usuario que tiene más de {len(resultados)} correos sin leer "
            f"y que solo le vas a resumir los {len(resultados)} más recientes):"
        )
    else:
        cabecera = f"Tienes exactamente {len(resultados)} correos sin leer del {date}:"

    return f"{cabecera}\n\n" + "\n\n".join(resultados)

@tool
async def trash_spam_emails(limit: int = 10) -> str:
    """
    Mueve a la papelera los correos más recientes marcados como spam.
    Args:
        limit: Número máximo de correos de spam a mover a la papelera (por defecto 10, máximo 20).
    """
    with SessionLocal() as db:
        token = await check_google_token(db)
    if not token:
        return "AUTH_REQUIRED"

    # Evitar valores inválidos o demasiado grandes si el modelo alucina un número
    limit = max(1, min(limit, 20))
    headers = {"Authorization": f"Bearer {token}"}

    async with httpx.AsyncClient(timeout=15.0) as client:
        # 1. Listar los correos de la carpeta SPAM
        list_resp = await client.get(
            f"{GMAIL_BASE_URL}/messages",
            headers=headers,
            params={
                "labelIds": "SPAM",
                "includeSpamTrash": "true",
                "maxResults": limit,
            },
        )
        if list_resp.status_code == 403:
            return "Error de permisos: el token no tiene acceso para modificar Gmail. Vuelve a iniciar sesión en /google/login."
        list_resp.raise_for_status()

        data = list_resp.json()
        messages = data.get("messages", [])
        if not messages:
            return "No tienes correos en la carpeta de spam."

        has_more = "nextPageToken" in data
        restantes_estimados = max(0, data.get("resultSizeEstimate", len(messages)) - len(messages))

        # 2. Mover cada correo a la papelera en paralelo
        async def move_to_trash(msg_id: str) -> None:
            resp = await client.post(
                f"{GMAIL_BASE_URL}/messages/{msg_id}/trash",
                headers=headers,
            )
            resp.raise_for_status()

        await asyncio.gather(*(move_to_trash(m["id"]) for m in messages))

    cantidad = len(messages)
    if has_more:
        return (
            f"ACCIÓN COMPLETADA: Se han movido {cantidad} correos de spam a la papelera. "
            f"Quedan aproximadamente {restantes_estimados} más en spam. "
            f"Confirma primero al usuario los {cantidad} eliminados y luego pregunta si quiere seguir."
        )
    return f"ACCIÓN COMPLETADA: Se han movido {cantidad} correos de spam a la papelera. La carpeta de spam ha quedado vacía."

GMAIL_TOOLS = [get_unread_emails_by_date, trash_spam_emails]