from venv import logger

import httpx
from requests import Session
from datetime import date, datetime, timedelta, timezone
from langchain_core.tools import tool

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

CALENDAR_TOOLS = [get_events_by_date]