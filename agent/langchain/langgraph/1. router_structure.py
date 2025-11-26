import operator
from langgraph.graph import StateGraph 
from typing import TypedDict, Annotated
# from IPython.display import Image, display

class State(TypedDict):
    x: int
    # x: Annotated[int, operator.add]

def plus_1(state: State):
    return {"x": state["x"] + 1}

def minus_2(state: State):
    return {"x": state["x"] - 2}

def routing_function(state: State):
    if state["x"] > 0:
        return True
    else:
        return False

builder = StateGraph(State)

builder.add_node("plus_1_1", plus_1)
builder.add_node("minus_2", minus_2)
builder.add_node("plus_1_2", plus_1)
builder.set_entry_point("plus_1_1")
builder.add_conditional_edges("plus_1_1", routing_function, {True: "minus_2", False: "plus_1_2"})

graph = builder.compile()

# display(Image(graph.get_graph().draw_mermaid_png()))