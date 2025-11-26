import operator
from enum import Enum
from typing import TypedDict, Annotated
from pydantic import BaseModel, Field
from langchain_ollama import ChatOllama
from langchain_core.tools import tool
from langchain_core.messages import AnyMessage, HumanMessage
from langgraph.graph import StateGraph, START, END 
from langgraph.prebuilt import ToolNode
from suntime import sun_time_today

class State(TypedDict):
    messages: Annotated[list[AnyMessage], operator.add]

class RiseSet(str, Enum):
    sunrise = "sunrise"
    sunset = "sunset"

class CitySun(BaseModel):
    city_name: str = Field(description="Name of a city in the Netherlands.")
    rise_or_set: RiseSet = Field(description="Sunrise or sunset.")

llm = ChatOllama(model="qwen3:0.6b")
structured_llm = llm.with_structured_output(CitySun)

def query(state: State):
    messages = state['messages']
    response = structured_llm.invoke(messages)
    print("MODEL WITH STRUCTURED OUTPUT:", response)
    return {"messages": [response]}

tools = [tool(args_schema = CitySun)(sun_time_today)]
model_with_tools = llm.bind_tools(tools)
tool_node = ToolNode(tools)

def execute(state: State):
    messages = state['messages'][-1]
    msg = model_with_tools.invoke(str(messages))
    print("MODEL_WITH_TOOLS:", msg)
    response = tool_node.invoke({"messages": [msg]})
    return {"messages": [response]}

builder = StateGraph(state_schema = State)
# add nodes
builder.add_node("query", query)
builder.add_node("execute", execute)
# add edges
builder.add_edge(START, "query")
builder.add_edge("query", "execute")
builder.add_edge("execute", END)

graph = builder.compile()

query = "Hi, please tell me what is the sunset time in the Hague."
input_message = {"messages": [HumanMessage(content=query)]}
result = graph.invoke(input_message)
print(result)
