from langchain.agents import create_agent
from langchain_core.messages import SystemMessage, AIMessage

from app.core.llm import get_document_llm
from app.prompts.drive_prompt import build_drive_prompt
from app.tools.drive_tools import DRIVE_TOOLS
from app.utils.timezone import DEFAULT_TIMEZONE

drive_agent = create_agent(
    model=get_document_llm(),
    tools=DRIVE_TOOLS
)

async def drive_node(state: dict):
    name = state.get("user_name", "Usuario")
    user_timezone = state.get("user_timezone", DEFAULT_TIMEZONE)
    
    dynamic_prompt = build_drive_prompt(name, user_timezone)
    system_msg = SystemMessage(content=dynamic_prompt)
    
    messages_for_agent = [system_msg] + state["messages"]
    
    try:
        response = await drive_agent.ainvoke({"messages": messages_for_agent})
        nuevo_mensaje = response["messages"][-1]
    except Exception as e:
        error_str = str(e)
        if "413" in error_str or "Request too large" in error_str:
            nuevo_mensaje = AIMessage(
                content="El documento es demasiado largo y supera el límite de tokens permitido por el modelo. Prueba con un archivo más corto."
            )
        elif "429" in error_str or "rate_limit_exceeded" in error_str:
            nuevo_mensaje = AIMessage(
                content="He alcanzado el límite de tokens por minuto para leer documentos. Espera un minuto y vuelve a intentarlo."
            )
        else:
            print(f"[DRIVE NODE ERROR] {e}")
            nuevo_mensaje = AIMessage(
                content="Ha ocurrido un error inesperado al procesar tu petición en Google Drive."
            )
    
    return {"messages": [nuevo_mensaje]}