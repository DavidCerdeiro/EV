import base64
import httpx
from requests import Session
from datetime import date, datetime, timedelta, timezone
from langchain_core.tools import tool

from app.models.token import AppToken
from app.core.config import settings
from app.core.database import SessionLocal

async def check_spotify_token(db: Session) -> str | None:
    token = db.query(AppToken).filter(AppToken.application == "spotify").first()
    if not token:
        return None

    now = datetime.now(timezone.utc)
    if token.expires_at and token.expires_at > now + timedelta(minutes=5):
        return token.token

    if not token.refresh_token:
        return None

    auth_string = f"{settings.SPOTIFY_CLIENT_ID}:{settings.SPOTIFY_CLIENT_SECRET}"
    auth_base64 = base64.b64encode(auth_string.encode("utf-8")).decode("utf-8")

    headers = {
        "Authorization": f"Basic {auth_base64}",
        "Content-Type": "application/x-www-form-urlencoded",
    }
    payload = {
        "grant_type": "refresh_token",
        "refresh_token": token.refresh_token,
    }

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(
                "https://accounts.spotify.com/api/token",
                data=payload,
                headers=headers,
            )
    except httpx.HTTPError:
        return None

    if response.status_code == 200:
        token_data = response.json()
        token.token = token_data.get("access_token")
        token.expires_at = now + timedelta(seconds=int(token_data.get("expires_in", 3600)))

        if new_refresh_token := token_data.get("refresh_token"):
            token.refresh_token = new_refresh_token

        db.commit()
        return token.token

    if response.status_code == 400 and "invalid_grant" in response.text:
        db.delete(token)
        db.commit()

    return None

async def _get_access_token() -> str | None:
    db = SessionLocal()
    try:
        return await check_spotify_token(db)
    finally:
        db.close()

@tool
async def search_spotify_track(query: str, artist: str | None = None) -> str:
    """
    Busca canciones en Spotify por título y, opcionalmente, por artista.
    Devuelve una lista con el título, artista, álbum y el URI de Spotify necesario
    para reproducirla o añadirla a la cola.
    """
    access_token = await _get_access_token()
    if not access_token:
        return (
            "Error: El usuario no tiene Spotify conectado o su sesión ha expirado. "
            "Indícale que debe vincular su cuenta de Spotify primero."
        )

    # Si el usuario especificó artista, afinamos la búsqueda con la sintaxis de Spotify
    search_query = f"track:{query} artist:{artist}" if artist else query

    url = "https://api.spotify.com/v1/search"
    headers = {"Authorization": f"Bearer {access_token}"}
    params = {
        "q": search_query,
        "type": "track",
        "limit": 5,
        "market": "ES",
    }

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(url, headers=headers, params=params)
    except httpx.HTTPError:
        return "Error de conexión al intentar buscar en Spotify."

    if response.status_code != 200:
        return f"Error al buscar en Spotify (código {response.status_code})."

    items = response.json().get("tracks", {}).get("items", [])
    if not items:
        return f"No se encontraron canciones para la búsqueda: {query}."

    resultados = []
    for i, track in enumerate(items, start=1):
        name = track.get("name", "Desconocido")
        artists = ", ".join(a.get("name", "") for a in track.get("artists", []))
        album = track.get("album", {}).get("name", "Desconocido")
        uri = track.get("uri", "")
        resultados.append(f"{i}. {name} - {artists} (Álbum: {album}) | URI: {uri}")

    return "\n".join(resultados)




@tool
async def play_spotify_track(track_uri: str) -> str:
    """
    Reproduce una canción específica en el dispositivo activo de Spotify del usuario.
    Requiere el URI de la canción (formato 'spotify:track:...'), obtenido previamente
    con la herramienta de búsqueda. Solo funciona para cuentas Spotify Premium.
    """
    if not track_uri.startswith("spotify:track:"):
        return (
            "Error: El formato del URI no es válido. Debe ser 'spotify:track:...'. "
            "Usa primero search_spotify_track para obtener el URI correcto."
        )

    access_token = await _get_access_token()
    if not access_token:
        return (
            "Error: El usuario no tiene Spotify conectado o su sesión ha expirado. "
            "Indícale que debe vincular su cuenta de Spotify primero."
        )

    url = "https://api.spotify.com/v1/me/player/play"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }
    payload = {"uris": [track_uri]}

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.put(url, headers=headers, json=payload)
    except httpx.HTTPError:
        return "Error de conexión al intentar reproducir la canción en Spotify."

    if response.status_code in (200, 202, 204):
        return "Reproducción iniciada correctamente."

    if response.status_code == 403:
        return (
            "Error de permisos: Esta acción requiere una cuenta de Spotify Premium. "
            "Infórmale al usuario de esta limitación."
        )

    if response.status_code == 404:
        return (
            "Error: No se encontró ningún dispositivo activo en Spotify. "
            "Indícale al usuario que abra Spotify en su ordenador o móvil e inténtalo de nuevo."
        )

    return f"Error al intentar reproducir en Spotify (código {response.status_code})."

@tool
async def add_to_spotify_queue(track_uri: str) -> str:
    """
    Añade una canción a la cola de reproducción del dispositivo activo de Spotify.
    Requiere el URI de la canción (formato 'spotify:track:...'), obtenido previamente
    con la herramienta de búsqueda. Solo funciona para cuentas Spotify Premium.
    """
    if not track_uri.startswith("spotify:track:"):
        return (
            "Error: El formato del URI no es válido. Debe ser 'spotify:track:...'. "
            "Usa primero search_spotify_track para obtener el URI correcto."
        )

    access_token = await _get_access_token()
    if not access_token:
        return (
            "Error: El usuario no tiene Spotify conectado o su sesión ha expirado. "
            "Indícale que debe vincular su cuenta de Spotify primero."
        )

    url = "https://api.spotify.com/v1/me/player/queue"
    headers = {"Authorization": f"Bearer {access_token}"}
    params = {"uri": track_uri}

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(url, headers=headers, params=params)
    except httpx.HTTPError:
        return "Error de conexión al intentar añadir la canción a la cola en Spotify."

    if response.status_code in (200, 202, 204):
        return "Canción añadida a la cola de reproducción correctamente."

    if response.status_code == 403:
        return (
            "Error de permisos: Añadir canciones a la cola requiere Spotify Premium. "
            "Infórmale al usuario de esta limitación."
        )

    if response.status_code == 404:
        return (
            "Error: No se encontró ningún dispositivo activo en Spotify. "
            "Indícale al usuario que abra Spotify en su ordenador o móvil e inténtalo de nuevo."
        )

    return f"Error al añadir la canción a la cola en Spotify (código {response.status_code})."

SPOTIFY_TOOLS = [search_spotify_track, play_spotify_track, add_to_spotify_queue]