from langchain.agents import create_agent
from langchain_core.messages import SystemMessage

from app.core.llm import get_assistant_llm
from app.prompts.gmail_prompt import build_gmail_prompt
from app.tools.gmail_tools import GMAIL_TOOLS

gmail_agent = create_agent(
    model=get_assistant_llm(),
    tools=GMAIL_TOOLS
)

async def gmail_node(state: dict):
    dynamic_prompt = build_gmail_prompt(state["user_name"])
    system_msg = SystemMessage(content=dynamic_prompt)
    
    messages_for_agent = [system_msg] + state["messages"]
    
    response = await gmail_agent.ainvoke({"messages": messages_for_agent})
    
    nuevo_mensaje = response["messages"][-1]
    
    return {"messages": [nuevo_mensaje]}