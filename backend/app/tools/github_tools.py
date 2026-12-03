import logging
import os
from typing import Optional
import httpx
from langchain_core.tools import tool

from app.core.config import settings

logger = logging.getLogger(__name__)

GITHUB_API_BASE = "https://api.github.com"
_CACHED_OWNER: Optional[str] = None


def _get_github_headers() -> Optional[dict]:
    token = settings.GITHUB_TOKEN
    if not token:
        return None
    return {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }


async def _resolve_owner(client: httpx.AsyncClient, headers: dict, owner: Optional[str]) -> str:
    global _CACHED_OWNER
    if owner:
        return owner
    if _CACHED_OWNER:
        return _CACHED_OWNER

    response = await client.get(f"{GITHUB_API_BASE}/user", headers=headers)
    response.raise_for_status()
    _CACHED_OWNER = response.json()["login"]
    return _CACHED_OWNER


@tool
async def list_github_repos(limit: int = 10):
    """
    Lista los repositorios recientes del usuario en GitHub.
    limit: Número máximo de repositorios a devolver (opcional; por defecto 10).
    """
    headers = _get_github_headers()
    if not headers:
        return "GITHUB_TOKEN no está configurado en el servidor."

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{GITHUB_API_BASE}/user/repos",
                headers=headers,
                params={"sort": "updated", "per_page": min(limit, 30)},
            )
        response.raise_for_status()
    except httpx.HTTPStatusError as e:
        logger.error(f"Error HTTP de GitHub ({e.response.status_code}): {e.response.text}")
        return "Error al listar los repositorios de GitHub."
    except httpx.HTTPError as e:
        logger.error(f"Error de conexión con GitHub: {e}")
        return "Error de conexión al listar los repositorios de GitHub."

    repos = response.json()
    if not repos:
        return "No se encontraron repositorios en GitHub."

    return {
        "count": len(repos),
        "repos": [
            {
                "name": r.get("name"),
                "owner": r.get("owner", {}).get("login"),
                "private": r.get("private"),
                "updated_at": r.get("updated_at"),
            }
            for r in repos
        ],
    }


@tool
async def list_github_issues(
    repo: str,
    owner: Optional[str] = None,
    state: str = "open",
    limit: int = 10,
):
    """
    Lista los issues de un repositorio de GitHub (excluyendo pull requests).
    repo: Nombre del repositorio (ejemplo: 'EV').
    owner: Usuario u organización propietaria del repositorio (opcional; si no se indica, se usa el usuario autenticado).
    state: Estado de los issues: 'open', 'closed' o 'all' (opcional; por defecto 'open').
    limit: Número máximo de issues a devolver (opcional; por defecto 10).
    """
    headers = _get_github_headers()
    if not headers:
        return "GITHUB_TOKEN no está configurado en el servidor."

    try:
        async with httpx.AsyncClient() as client:
            resolved_owner = await _resolve_owner(client, headers, owner)
            response = await client.get(
                f"{GITHUB_API_BASE}/repos/{resolved_owner}/{repo}/issues",
                headers=headers,
                params={"state": state, "per_page": min(limit * 2, 50)},
            )
        response.raise_for_status()
    except httpx.HTTPStatusError as e:
        logger.error(f"Error HTTP de GitHub ({e.response.status_code}): {e.response.text}")
        if e.response.status_code == 404:
            return f"No se encontró el repositorio '{repo}'."
        return "Error al listar los issues de GitHub."
    except httpx.HTTPError as e:
        logger.error(f"Error de conexión con GitHub: {e}")
        return "Error de conexión al listar los issues de GitHub."

    # GitHub incluye pull requests en /issues; los filtramos
    issues = [i for i in response.json() if "pull_request" not in i][:limit]
    if not issues:
        return f"No hay issues en estado '{state}' en el repositorio {repo}."

    return {
        "repo": f"{resolved_owner}/{repo}",
        "count": len(issues),
        "issues": [
            {
                "number": i.get("number"),
                "title": i.get("title"),
                "state": i.get("state"),
                "created_at": i.get("created_at"),
            }
            for i in issues
        ],
    }


@tool
async def create_github_issue(
    repo: str,
    title: str,
    body: Optional[str] = None,
    owner: Optional[str] = None,
):
    """
    Crea un nuevo issue en un repositorio de GitHub.
    repo: Nombre del repositorio (ejemplo: 'EV').
    title: Título claro y conciso del issue.
    body: Descripción detallada del issue (opcional).
    owner: Usuario u organización propietaria del repositorio (opcional; si no se indica, se usa el usuario autenticado).
    """
    headers = _get_github_headers()
    if not headers:
        return "GITHUB_TOKEN no está configurado en el servidor."

    issue_data = {"title": title}
    if body:
        issue_data["body"] = body

    try:
        async with httpx.AsyncClient() as client:
            resolved_owner = await _resolve_owner(client, headers, owner)
            response = await client.post(
                f"{GITHUB_API_BASE}/repos/{resolved_owner}/{repo}/issues",
                headers=headers,
                json=issue_data,
            )
        response.raise_for_status()
    except httpx.HTTPStatusError as e:
        logger.error(f"Error HTTP de GitHub ({e.response.status_code}): {e.response.text}")
        if e.response.status_code == 404:
            return f"No se encontró el repositorio '{repo}'."
        if e.response.status_code == 403:
            return "El token de GitHub no tiene permisos de escritura para crear issues en este repositorio."
        return "Error al crear el issue en GitHub."
    except httpx.HTTPError as e:
        logger.error(f"Error de conexión con GitHub: {e}")
        return "Error de conexión al crear el issue en GitHub."

    created = response.json()
    return {
        "status": "created",
        "repo": f"{resolved_owner}/{repo}",
        "number": created.get("number"),
        "title": created.get("title"),
    }


@tool
async def list_github_pull_requests(
    repo: str,
    owner: Optional[str] = None,
    state: str = "open",
    limit: int = 10,
):
    """
    Lista las pull requests de un repositorio de GitHub.
    repo: Nombre del repositorio (ejemplo: 'EV').
    owner: Usuario u organización propietaria del repositorio (opcional; si no se indica, se usa el usuario autenticado).
    state: Estado de las pull requests: 'open', 'closed' o 'all' (opcional; por defecto 'open').
    limit: Número máximo de pull requests a devolver (opcional; por defecto 10).
    """
    headers = _get_github_headers()
    if not headers:
        return "GITHUB_TOKEN no está configurado en el servidor."

    try:
        async with httpx.AsyncClient() as client:
            resolved_owner = await _resolve_owner(client, headers, owner)
            response = await client.get(
                f"{GITHUB_API_BASE}/repos/{resolved_owner}/{repo}/pulls",
                headers=headers,
                params={"state": state, "per_page": min(limit, 30)},
            )
        response.raise_for_status()
    except httpx.HTTPStatusError as e:
        logger.error(f"Error HTTP de GitHub ({e.response.status_code}): {e.response.text}")
        if e.response.status_code == 404:
            return f"No se encontró el repositorio '{repo}'."
        return "Error al listar las pull requests de GitHub."
    except httpx.HTTPError as e:
        logger.error(f"Error de conexión con GitHub: {e}")
        return "Error de conexión al listar las pull requests de GitHub."

    prs = response.json()
    if not prs:
        return f"No hay pull requests en estado '{state}' en el repositorio {repo}."

    return {
        "repo": f"{resolved_owner}/{repo}",
        "count": len(prs),
        "pull_requests": [
            {
                "number": p.get("number"),
                "title": p.get("title"),
                "state": p.get("state"),
                "author": p.get("user", {}).get("login"),
                "created_at": p.get("created_at"),
            }
            for p in prs
        ],
    }


@tool
async def get_pull_request_details(
    repo: str,
    pr_number: int,
    owner: Optional[str] = None,
):
    """
    Obtiene los detalles y los archivos modificados de una pull request para resumirla.
    repo: Nombre del repositorio (ejemplo: 'EV').
    pr_number: Número entero de la pull request.
    owner: Usuario u organización propietaria del repositorio (opcional; si no se indica, se usa el usuario autenticado).
    """
    headers = _get_github_headers()
    if not headers:
        return "GITHUB_TOKEN no está configurado en el servidor."

    try:
        async with httpx.AsyncClient() as client:
            resolved_owner = await _resolve_owner(client, headers, owner)
            base_url = f"{GITHUB_API_BASE}/repos/{resolved_owner}/{repo}/pulls/{pr_number}"

            pr_response = await client.get(base_url, headers=headers)
            pr_response.raise_for_status()

            files_response = await client.get(
                f"{base_url}/files",
                headers=headers,
                params={"per_page": 15},
            )
            files_response.raise_for_status()
    except httpx.HTTPStatusError as e:
        logger.error(f"Error HTTP de GitHub ({e.response.status_code}): {e.response.text}")
        if e.response.status_code == 404:
            return f"No se encontró la pull request #{pr_number} en el repositorio '{repo}'."
        return "Error al obtener los detalles de la pull request."
    except httpx.HTTPError as e:
        logger.error(f"Error de conexión con GitHub: {e}")
        return "Error de conexión al obtener los detalles de la pull request."

    pr = pr_response.json()
    files = files_response.json()

    return {
        "repo": f"{resolved_owner}/{repo}",
        "number": pr.get("number"),
        "title": pr.get("title"),
        "state": pr.get("state"),
        "author": pr.get("user", {}).get("login"),
        "body": (pr.get("body") or "")[:1000],
        "changed_files": pr.get("changed_files"),
        "additions": pr.get("additions"),
        "deletions": pr.get("deletions"),
        "files": [
            {
                "filename": f.get("filename"),
                "status": f.get("status"),
                "additions": f.get("additions"),
                "deletions": f.get("deletions"),
                "patch_preview": (f.get("patch") or "")[:300],
            }
            for f in files
        ],
    }

GITHUB_TOOLS = [
    list_github_repos,
    list_github_issues,
    create_github_issue,
    list_github_pull_requests,
    get_pull_request_details,
]