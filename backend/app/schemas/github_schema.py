from typing import Optional
from pydantic import BaseModel, Field

class ListReposInput(BaseModel):
    limit: int = Field(default=10, description="Número máximo de repositorios a devolver.")


class ListIssuesInput(BaseModel):
    repo: str = Field(..., description="Nombre del repositorio (ej. 'EV').")
    owner: Optional[str] = Field(default=None, description="Usuario u organización propietaria. Opcional si es del usuario autenticado.")
    state: str = Field(default="open", description="Estado de los issues: 'open', 'closed' o 'all'.")
    limit: int = Field(default=10, description="Máximo de issues a devolver.")


class CreateIssueInput(BaseModel):
    repo: str = Field(..., description="Nombre del repositorio.")
    title: str = Field(..., description="Título claro y conciso del issue.")
    body: Optional[str] = Field(default="", description="Descripción detallada del issue.")
    owner: Optional[str] = Field(default=None, description="Propietario del repositorio. Opcional si es del usuario autenticado.")


class ListPRsInput(BaseModel):
    repo: str = Field(..., description="Nombre del repositorio.")
    owner: Optional[str] = Field(default=None, description="Propietario del repositorio. Opcional.")
    state: str = Field(default="open", description="Estado: 'open', 'closed' o 'all'.")
    limit: int = Field(default=10, description="Máximo de pull requests a devolver.")


class GetPRDetailsInput(BaseModel):
    repo: str = Field(..., description="Nombre del repositorio.")
    pr_number: int = Field(..., description="Número de la pull request.")
    owner: Optional[str] = Field(default=None, description="Propietario del repositorio. Opcional.")