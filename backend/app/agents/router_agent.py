from pydantic import BaseModel, Field
from typing import Literal
from langchain_core.messages import SystemMessage

from app.core.llm import get_router_llm

class Route(BaseModel):
    next_agent: Literal["weather_agent", "general_agent", "calendar_agent", "gmail_agent", "drive_agent", "github_agent", "spotify_agent", "note_agent"] = Field(
        description="El agente encargado de resolver la petición del usuario."
    )

async def router_agent(state: dict) -> str:
    """
    Determina qué agente debe manejar la petición del usuario.
    """
    system_prompt = SystemMessage(content="""
    Eres el ENRUTADOR PRINCIPAL del asistente de voz E.V.
    REGLA CRÍTICA ABSOLUTA: NO respondas a las preguntas del usuario. NUNCA generes texto conversacional.
    Tu ÚNICA tarea es clasificar la intención del último mensaje del usuario y responder EXCLUSIVAMENTE con un objeto JSON con la clave "next_agent" y uno de estos valores exactos:
    - "weather_agent": Consultas sobre el clima, temperatura, pronósticos.
    - "general_agent": Saludos, chistes, preguntas generales, o cualquier cosa que no encaje en los anteriores.
    - "calendar_agent": Consultas y modificación de eventos del calendario del usuario.
    - "gmail_agent": Consultas de correos electrónicos y eliminar spam de la bandeja de entrada.
    - "drive_agent": Consultas y gestión de archivos en Google Drive.
    - "github_agent": Consultas sobre repositorios, consulta y creación de issues, y resúmenes de Pull Requests de GitHub.
    - "spotify_agent": Reproducir música, buscar canciones, poner canciones en cola o gestionar listas de reproducción en Spotify.
    - "note_agent": Guardar apuntes, recordatorios personales o información técnica ("apunta", "guarda esto", "toma nota"), y buscar o recordar información personal o apuntes guardados previamente por el usuario.
        """)

    messages = [system_prompt] + state["messages"]
    structured_llm = get_router_llm().with_structured_output(Route, method="json_mode")
    
    response = await structured_llm.ainvoke(messages)

    return response.next_agent