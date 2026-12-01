from venv import logger

import httpx
from requests import Session
from datetime import date, datetime, timedelta, timezone
from langchain_core.tools import tool
from typing import Optional
from urllib.parse import quote

from app.models.token import AppToken
from app.core.config import settings
from app.core.database import SessionLocal

async def check_google_token(db: Session = None):
    """
    Verifica si el token de Google está presente en la base de datos y es válido. Si no es válido pero el refresh token sí, obtenemos un nuevo token de acceso.
    
    **Parámetros:**
    - **db**: Sesión de la base de datos.
    
    **Retorna:**
    - El token de Google válido si existe, None en caso contrario.
    """
    token = db.query(AppToken).filter(AppToken.application == "google").first()
    if token and token.expires_at:
        if token.expires_at > datetime.now(timezone.utc) + timedelta(minutes=5):
            return token.token  # Token válido
        if token.refresh_token:
            token_url = "https://oauth2.googleapis.com/token"
            payload = {
                "client_id": settings.GOOGLE_CLIENT_ID,
                "client_secret": settings.GOOGLE_CLIENT_SECRET,
                "refresh_token": token.refresh_token,
                "grant_type": "refresh_token"
            }
            async with httpx.AsyncClient() as client:
                    response = await client.post(token_url, data=payload)
            if response.status_code == 200:
                token_data = response.json()
                token.token = token_data.get("access_token")
                token.expires_at = datetime.now(timezone.utc) + timedelta(seconds=int(token_data.get("expires_in", 0)))
                db.commit()
                return token.token  # Nuevo token válido
            # Si el refresh token es inválido, eliminamos el token de la base de datos
            if response.status_code == 400 and "invalid_grant" in response.text:
                db.delete(token)
                db.commit()
                return None
    return None

from zoneinfo import ZoneInfo

@tool
async def get_events_by_date(target_date: str):
    """
    Obtiene los eventos del calendario de Google para una fecha concreta.
    target_date: Fecha en formato YYYY-MM-DD (ejemplo: '2026-11-20').
    """
    with SessionLocal() as db:
        token = await check_google_token(db)
    if not token:
        return "AUTH_REQUIRED"

    try:
        parsed_date = date.fromisoformat(target_date)
    except ValueError:
        return "Formato de fecha inválido. Usa YYYY-MM-DD."

    tz = ZoneInfo("Europe/Madrid")
    start_of_day = datetime.combine(parsed_date, datetime.min.time(), tzinfo=tz).isoformat()
    end_of_day = datetime.combine(parsed_date, datetime.max.time(), tzinfo=tz).isoformat()

    params = {
        "timeMin": start_of_day,
        "timeMax": end_of_day,
        "singleEvents": "true",
        "orderBy": "startTime",
    }
    headers = {"Authorization": f"Bearer {token}"}

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "https://www.googleapis.com/calendar/v3/calendars/primary/events",
                headers=headers,
                params=params,
            )
        response.raise_for_status()
    except httpx.HTTPStatusError as e:
        logger.error(f"Error HTTP de Google Calendar ({e.response.status_code}): {e.response.text}")
        return "Error al obtener eventos de Google Calendar."
    except httpx.HTTPError as e:
        logger.error(f"Error de conexión con Google Calendar: {e}")
        return "Error de conexión al consultar Google Calendar."

    items = response.json().get("items", [])

    events = []
    for item in items:
        start = item.get("start", {})
        end = item.get("end", {})
        is_all_day = "date" in start and "dateTime" not in start

        events.append({
            "id": item.get("id"),
            "title": item.get("summary", "Sin título"),
            "start": start.get("dateTime") or start.get("date"),
            "end": end.get("dateTime") or end.get("date"),
            "all_day": is_all_day,
            "location": item.get("location"),
        })

    return {
        "date": target_date,
        "total_events": len(events),
        "events": events,
    }    

@tool
async def create_event(
    summary: str,
    start_time: str,
    end_time: Optional[str] = None,
    location: Optional[str] = None,
    description: Optional[str] = None,
):
    """
    Crea un evento en el calendario de Google.
    summary: Título del evento.
    start_time: Fecha y hora de inicio en formato ISO 8601 (ejemplo: '2026-11-25T17:00:00').
    end_time: Fecha y hora de fin en formato ISO 8601 (opcional; si no se indica, dura 1 hora).
    location: Ubicación del evento (opcional).
    description: Descripción del evento (opcional).
    """
    with SessionLocal() as db:
        token = await check_google_token(db)
    if not token:
        return "AUTH_REQUIRED"

    tz = ZoneInfo("Europe/Madrid")

    try:
        start_dt = datetime.fromisoformat(start_time)
        if start_dt.tzinfo is None:
            start_dt = start_dt.replace(tzinfo=tz)

        if end_time:
            end_dt = datetime.fromisoformat(end_time)
            if end_dt.tzinfo is None:
                end_dt = end_dt.replace(tzinfo=tz)
        else:
            end_dt = start_dt + timedelta(hours=1)
    except ValueError:
        return "Formato de fecha u hora inválido. Usa formato ISO 8601 (YYYY-MM-DDTHH:MM:SS)."

    if end_dt <= start_dt:
        return "La hora de finalización debe ser posterior a la hora de inicio."

    event_data = {
        "summary": summary,
        "start": {"dateTime": start_dt.isoformat(), "timeZone": "Europe/Madrid"},
        "end": {"dateTime": end_dt.isoformat(), "timeZone": "Europe/Madrid"},
    }

    if location:
        event_data["location"] = location
    if description:
        event_data["description"] = description

    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://www.googleapis.com/calendar/v3/calendars/primary/events",
                headers=headers,
                json=event_data,
            )
        response.raise_for_status()
    except httpx.HTTPStatusError as e:
        logger.error(f"Error HTTP de Google Calendar ({e.response.status_code}): {e.response.text}")
        return "Error al crear evento en Google Calendar."
    except httpx.HTTPError as e:
        logger.error(f"Error de conexión con Google Calendar: {e}")
        return "Error de conexión al crear evento en Google Calendar."

    created = response.json()
    return {
        "status": "created",
        "id": created.get("id"),
        "title": created.get("summary"),
        "start": created.get("start", {}).get("dateTime"),
        "end": created.get("end", {}).get("dateTime"),
    }

@tool
async def delete_event(event_id: str):
    """
    Elimina un evento del calendario de Google.
    event_id: ID exacto del evento a eliminar (obtenido previamente con get_events_by_date).
    """
    with SessionLocal() as db:
        token = await check_google_token(db)
    if not token:
        return "AUTH_REQUIRED"

    clean_id = quote(event_id.strip(), safe="")
    headers = {"Authorization": f"Bearer {token}"}

    try:
        async with httpx.AsyncClient() as client:
            response = await client.delete(
                f"https://www.googleapis.com/calendar/v3/calendars/primary/events/{clean_id}",
                headers=headers,
            )
        response.raise_for_status()
    except httpx.HTTPStatusError as e:
        if e.response.status_code in (404, 410):
            return {
                "status": "not_found",
                "message": "No se ha encontrado ningún evento con ese ID. No se ha eliminado nada. Informa al usuario de que el evento no existe."
            }
        logger.error(f"Error HTTP de Google Calendar ({e.response.status_code}): {e.response.text}")
        return "Error al eliminar el evento en Google Calendar."
    except httpx.HTTPError as e:
        logger.error(f"Error de conexión con Google Calendar: {e}")
        return "Error de conexión al eliminar el evento en Google Calendar."

    return {"status": "deleted", "message": "Evento eliminado correctamente."}

@tool
async def move_event(event_id: str, new_start_time: str, new_end_time: Optional[str] = None):
    """
    Reprograma un evento del calendario de Google a una nueva fecha y hora.
    event_id: ID exacto del evento a reprogramar (obtenido previamente con get_events_by_date).
    new_start_time: Nueva fecha y hora de inicio en formato ISO 8601 (ejemplo: '2026-11-25T17:00:00').
    new_end_time: Nueva fecha y hora de fin en formato ISO 8601 (opcional; si no se indica, dura 1 hora).
    """
    with SessionLocal() as db:
        token = await check_google_token(db)
    if not token:
        return "AUTH_REQUIRED"

    tz = ZoneInfo("Europe/Madrid")

    try:
        new_start_dt = datetime.fromisoformat(new_start_time)
        if new_start_dt.tzinfo is None:
            new_start_dt = new_start_dt.replace(tzinfo=tz)

        if new_end_time:
            new_end_dt = datetime.fromisoformat(new_end_time)
            if new_end_dt.tzinfo is None:
                new_end_dt = new_end_dt.replace(tzinfo=tz)
        else:
            new_end_dt = new_start_dt + timedelta(hours=1)
    except ValueError:
        return "Formato de fecha u hora inválido. Usa formato ISO 8601 (YYYY-MM-DDTHH:MM:SS)."

    if new_end_dt <= new_start_dt:
        return "La nueva hora de finalización debe ser posterior a la nueva hora de inicio."

    event_data = {
        "start": {"dateTime": new_start_dt.isoformat(), "timeZone": "Europe/Madrid"},
        "end": {"dateTime": new_end_dt.isoformat(), "timeZone": "Europe/Madrid"},
    }

    clean_id = quote(event_id.strip(), safe="")
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

    try:
        async with httpx.AsyncClient() as client:
            response = await client.patch(
                f"https://www.googleapis.com/calendar/v3/calendars/primary/events/{clean_id}",
                headers=headers,
                json=event_data,
            )
        response.raise_for_status()
    except httpx.HTTPStatusError as e:
        if e.response.status_code in (404, 410):
            return {
                "status": "not_found",
                "message": "No se ha encontrado ningún evento con ese ID. No se ha reprogramado nada. Informa al usuario de que el evento no existe."
            }
        logger.error(f"Error HTTP de Google Calendar ({e.response.status_code}): {e.response.text}")
        return "Error al reprogramar el evento en Google Calendar."
    except httpx.HTTPError as e:
        logger.error(f"Error de conexión con Google Calendar: {e}")
        return "Error de conexión al reprogramar el evento en Google Calendar."

    updated = response.json()
    return {
        "status": "moved",
        "title": updated.get("summary"),
        "start": updated.get("start", {}).get("dateTime"),
        "end": updated.get("end", {}).get("dateTime"),
        "message": "Evento reprogramado correctamente.",
    }
    
CALENDAR_TOOLS = [get_events_by_date, create_event, delete_event, move_event]