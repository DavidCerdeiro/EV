from langchain.agents import create_agent
from langchain_core.messages import SystemMessage

from app.core.llm import get_assistant_llm
from app.prompts.spotify_prompt import build_spotify_prompt
from app.tools.spotify_tools import SPOTIFY_TOOLS

spotify_agent = create_agent(
    model=get_assistant_llm(),
    tools=SPOTIFY_TOOLS,
    )

async def spotify_node(state: dict):
    name = state.get("user_name", "Usuario")
    
    dynamic_prompt = build_spotify_prompt(name)
    system_msg = SystemMessage(content=dynamic_prompt)
    
    messages_for_agent = [system_msg] + state["messages"]
    
    response = await spotify_agent.ainvoke({"messages": messages_for_agent})
    
    nuevo_mensaje = response["messages"][-1]
    
    return {"messages": [nuevo_mensaje]}