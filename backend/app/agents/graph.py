from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from typing import TypedDict, Annotated
from langchain_core.messages import RemoveMessage

from app.agents.router_agent import router_agent
from app.agents.general_agent import general_node
from app.agents.weather_agent import weather_node
from app.agents.calendar_agent import calendar_node
from app.agents.gmail_agent import gmail_node
from app.agents.drive_agent import drive_node
from app.agents.github_agent import github_node
from app.agents.spotify_agent import spotify_node
from app.agents.note_agent import note_node
def trim_messages_node(state: dict):
    """Mantiene solo los últimos 12 mensajes en el estado global."""
    messages = state["messages"]
    
    if len(messages) <= 12:
        return {"messages": []} # No hay cambios
    
    # Identificamos los mensajes sobrantes (todos excepto los últimos 12)
    messages_to_remove = messages[:-12]
    
    # Devolvemos las instrucciones de borrado para el reducer
    return {
        "messages": [RemoveMessage(id=m.id) for m in messages_to_remove]
    }

class AgentState(TypedDict):
    messages: Annotated[list, add_messages]
    user_name: str
    user_timezone: str

workflow = StateGraph(AgentState)

workflow.add_node("trim_messages", trim_messages_node)
workflow.add_node("weather_agent", weather_node)
workflow.add_node("general_agent", general_node)
workflow.add_node("calendar_agent", calendar_node)
workflow.add_node("gmail_agent", gmail_node)
workflow.add_node("drive_agent", drive_node)
workflow.add_node("github_agent", github_node)
workflow.add_node("spotify_agent", spotify_node)
workflow.add_node("note_agent", note_node)

workflow.add_edge(START, "trim_messages")

workflow.add_conditional_edges(
    "trim_messages",
    router_agent,
    {
        "weather_agent": "weather_agent",
        "general_agent": "general_agent",
        "calendar_agent": "calendar_agent",
        "gmail_agent": "gmail_agent",
        "drive_agent": "drive_agent",
        "github_agent": "github_agent",
        "spotify_agent": "spotify_agent",
        "note_agent": "note_agent"
    }
)

workflow.add_edge("weather_agent", END)
workflow.add_edge("general_agent", END)
workflow.add_edge("calendar_agent", END)
workflow.add_edge("gmail_agent", END)
workflow.add_edge("drive_agent", END)
workflow.add_edge("github_agent", END)
workflow.add_edge("spotify_agent", END)
workflow.add_edge("note_agent", END)

def get_compiled_graph(checkpointer):
    return workflow.compile(checkpointer=checkpointer)