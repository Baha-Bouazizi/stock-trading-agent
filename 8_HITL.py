# ====================== IMPORTS ======================
from typing import Annotated
from typing_extensions import TypedDict

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.tools import tool
from langchain_groq import ChatGroq

from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.checkpoint.memory import MemorySaver

from langsmith import traceable
from dotenv import load_dotenv
import os

load_dotenv()


# ====================== TOOLS ======================
@tool
def get_stock_price(symbol: str) -> float:
    """Retourne le prix fictif d'une action (en USD)."""
    prices = {
        "MSFT": 200.3,
        "AAPL": 100.4,
        "AMZN": 150.0,
        "RIL": 87.6
    }
    return prices.get(symbol.upper(), 0.0)


@tool
def buy_stocks(symbol: str, quantity: int) -> str:
    """Achète des actions au prix courant et retourne une confirmation."""
    price = get_stock_price.invoke({"symbol": symbol})
    if price == 0.0:
        return f"Erreur : le symbole {symbol} est inconnu."

    total = price * quantity
    return f"ACHAT EFFECTUÉ : {quantity} actions {symbol.upper()} à ${price:.2f} chacune → Total : ${total:.2f}"


tools = [get_stock_price, buy_stocks]

# ====================== LLM + SYSTEM PROMPT (anti-boucle) ======================
llm = ChatGroq(
    model="llama-3.1-8b-instant",
    temperature=0.2,
    max_tokens=512,
)

# Instruction système pour éviter les appels inutiles et les boucles
system_prompt = SystemMessage(content="""
You are a precise and efficient stock trading assistant.
Rules:
- NEVER call get_stock_price if the price is already in the conversation.
- ONLY call buy_stocks when the user explicitly wants to buy.
- When asked "total spent", calculate from previous confirmed purchases in the history.
- Do not repeat tool calls unnecessarily.
- Be concise.
""")

llm_with_tools = llm.bind_tools(tools)


# ====================== STATE ======================
class State(TypedDict):
    messages: Annotated[list, add_messages]


# ====================== NODES ======================
def chatbot(state: State):
    # On ajoute le system prompt au début si pas déjà présent
    messages = state["messages"]
    if not any(isinstance(m, SystemMessage) for m in messages):
        messages = [system_prompt] + messages
    return {"messages": [llm_with_tools.invoke(messages)]}


# ====================== GRAPH ======================
builder = StateGraph(State)

builder.add_node("chatbot", chatbot)
builder.add_node("tools", ToolNode(tools))

builder.add_edge(START, "chatbot")
builder.add_conditional_edges("chatbot", tools_condition)
builder.add_edge("tools", "chatbot")  # retour après tool
builder.add_edge("chatbot", END)

graph = builder.compile(checkpointer=MemorySaver())

# ====================== CONFIG ======================
config = {"configurable": {"thread_id": "stock_bot_session_1"}}


# ====================== FONCTION ASK (avec tracing) ======================
@traceable
def ask(query: str):
    result = graph.invoke(
        {"messages": [HumanMessage(content=query)]},
        config=config  # sécurité
    )
    print(result["messages"][-1].content)
    print("-" * 70)


# ====================== TESTS ======================
if __name__ == "__main__":
    ask("What is the current price of MSFT?")
    ask("Buy 10 MSFT stocks please.")
    ask("Now buy 5 AAPL stocks.")
    ask("And also buy 8 AMZN stocks.")
    ask("What is the total amount I have spent so far?")

    # Test rapide sans mémoire
    temp_config = {"configurable": {"thread_id": "temp"}}
    graph.invoke(
        {"messages": [HumanMessage(content="What is the price of RIL?")]},
        config=temp_config
    )
    # yrawaaa7:)