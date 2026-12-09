from langchain.agents import create_agent
from langchain_core.messages import SystemMessage, AIMessage

from app.core.llm import get_document_llm
from app.prompts.note_prompt import build_note_prompt
from app.utils.timezone import DEFAULT_TIMEZONE
from app.tools.note_tools import NOTE_TOOLS

note_agent = create_agent(
    model=get_document_llm(),
    tools=NOTE_TOOLS
    )

async def note_node(state: dict):
    name = state.get("user_name", "Usuario")
    user_timezone = state.get("user_timezone", DEFAULT_TIMEZONE)
    
    dynamic_prompt = build_note_prompt(name, user_timezone)
    system_msg = SystemMessage(content=dynamic_prompt)
    
    messages_for_agent = [system_msg] + state["messages"]
    
    try:
        response = await note_agent.ainvoke({"messages": messages_for_agent})
        nuevo_mensaje = response["messages"][-1]
    except Exception as e:
        error_str = str(e)
        if "413" in error_str or "Request too large" in error_str:
            nuevo_mensaje = AIMessage(
                content="La nota o el contexto es demasiado largo para procesarlo. Intenta resumirlo un poco."
            )
        elif "429" in error_str or "rate_limit_exceeded" in error_str:
            nuevo_mensaje = AIMessage(
                content="He alcanzado el límite de peticiones por minuto. Espera un momento y vuelve a intentarlo."
            )
        else:
            print(f"[NOTE NODE ERROR] {e}")
            nuevo_mensaje = AIMessage(
                content="Ha ocurrido un error inesperado al gestionar tus notas."
            )
    
    return {"messages": [nuevo_mensaje]}