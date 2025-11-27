import operator
from enum import Enum
from typing import TypedDict, Annotated, Union
from pydantic import BaseModel, Field
from langchain_ollama import ChatOllama
from langchain_core.tools import tool
from langchain_core.messages import AnyMessage, HumanMessage, SystemMessage 
from langgraph.graph import StateGraph, START
from langgraph.prebuilt import ToolNode
from suntime import sun_time_today
from fibonacci import fib

# graph states
class State(TypedDict):
    messages: Annotated[list[AnyMessage], operator.add]

# llm output structures
class FibonacciIndex(BaseModel):
    n: int = Field(description="The position of the fibonacci number.")

class RiseSet(str, Enum):
    sunrise = "sunrise"
    sunset = "sunset"  

class CitySun(BaseModel):
    city_name: str = Field(description="Name of a city in the Netherlands.")
    rise_or_set: RiseSet = Field(description="Sunrise or sunset.")

class ConversationalResponse(BaseModel):
    response: str = Field(description="A conversational response to the user's query")

class FinalResponse(BaseModel):
    final_output: Union[CitySun, FibonacciIndex, ConversationalResponse]

# llm instance
llm = ChatOllama(model="qwen3:0.6b")


# query node
def query(state: State):
    messages = state['messages']
    response = llm.with_structured_output(FinalResponse).invoke([SystemMessage(content=
"""
You don't know any febonacci number. When people asks what is the nth fibonacci number, your can only return the structured output.
"""
)] + messages)
    return {"messages": [response]}

tools = [tool(args_schema = CitySun)(sun_time_today), 
         tool(args_schema = FibonacciIndex)(fib)]
tool_node = ToolNode(tools)

# conversation node
def final_answer(state):
    messages = state['messages'][-1]
    response = messages.final_output.response
    return {"messages": [response]}

# tool invoke node
def execute(state: State):
    messages = state['messages'][-1]
    msg = llm.bind_tools(tools).invoke(str(messages))
    response = tool_node.invoke({"messages": [msg]})
    return {"messages": [response]}

def routing_function(state: State):
    result = state['messages'][-1]
    output = result.final_output
    if isinstance(output, ConversationalResponse):
        return False
    else:
        return True

def natural_response(state: State):
    last = state["messages"][-1]
    prompt = f"Convert this tool result into a friendly answer: {last}"
    reply = llm.invoke([SystemMessage(content=prompt)])
    return {"messages": [reply]}

builder = StateGraph(state_schema = State)
# add nodes
builder.add_node("query", query)
builder.add_node("execute", execute)
builder.add_node("natural_response", natural_response)
builder.add_node("final_answer", final_answer)
# add edges
builder.add_edge(START, "query")
builder.add_conditional_edges("query", routing_function, {True: "execute", False: "final_answer"})
builder.add_edge("execute", "natural_response")
builder.set_finish_point("natural_response")
builder.set_finish_point("final_answer")

graph = builder.compile()

query1 = "Hi, please tell me what is the sunset time in the Hague today."
query2 = "Hi, how are you."
query3 = "what is the fibonacci number at position 8?"

input_message = {"messages": [HumanMessage(content=query3)]}
result = graph.invoke(input_message)
print(result)
