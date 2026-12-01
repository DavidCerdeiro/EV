from langchain.agents import create_agent
from langchain_core.messages import SystemMessage

from app.core.llm import get_assistant_llm
from app.prompts.calendar_prompt import build_calendar_prompt
from app.tools.calendar_tools import CALENDAR_TOOLS

calendar_agent = create_agent(
    model=get_assistant_llm(),
    tools=CALENDAR_TOOLS,
)

async def calendar_node(state: dict):
    dinamic_prompt = build_calendar_prompt(state["user_name"])
    system_msg = SystemMessage(content=dinamic_prompt)
    
    messages_for_agent = [system_msg] + state["messages"]
    
    response = await calendar_agent.ainvoke({"messages": messages_for_agent})
    
    nuevo_mensaje = response["messages"][-1]
    
    return {"messages": [nuevo_mensaje]}