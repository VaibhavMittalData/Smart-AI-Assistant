from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage, HumanMessage
from langchain_groq import ChatGroq
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_community.tools import DuckDuckGoSearchRun
from langchain_core.tools import tool
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from dotenv import load_dotenv
import sqlite3
import requests
import os

load_dotenv()

con = sqlite3.connect(database='chatbot.db',check_same_thread=False)

llm = ChatGroq(model ="llama-3.3-70b-versatile",temperature=0.5)

# ----------------- RAG Setup -----------------
os.makedirs("chroma_db", exist_ok=True)
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
vector_store = Chroma(persist_directory="chroma_db", embedding_function=embeddings)

def process_pdf(file_path: str):
    loader = PyPDFLoader(file_path)
    docs = loader.load()
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    splits = text_splitter.split_documents(docs)
    vector_store.add_documents(documents=splits)
    return f"Successfully processed {len(splits)} chunks from the PDF."

@tool
def search_uploaded_documents(query: str) -> str:
    """Searches through the content of uploaded PDF documents to answer questions."""
    # Retrieve top 4 most chunks
    results = vector_store.similarity_search(query, k=4)
    if not results:
        return "No relevant information found in the uploaded documents."
    
    formatted_results = "\n\n".join([doc.page_content for doc in results])
    return formatted_results
# ---------------------------------------------

search_tool = DuckDuckGoSearchRun(region="us-en")

tools = [search_tool, search_uploaded_documents]
llm_with_tools = llm.bind_tools(tools)

class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]

def chat_node(state: ChatState):
    """LLM node that may answer or request a tool call."""
    messages = state["messages"]
    response = llm_with_tools.invoke(messages)
    return {"messages": [response]}

tool_node = ToolNode(tools)
# Checkpointer
checkpointer = SqliteSaver(conn=con)

graph = StateGraph(ChatState)
graph.add_node("chat_node", chat_node)
graph.add_node("tools", tool_node)

graph.add_edge(START, "chat_node")

graph.add_conditional_edges("chat_node",tools_condition)
graph.add_edge('tools', 'chat_node')

chatbot = graph.compile(checkpointer=checkpointer)

def retrive_all_threads():
    all_threads = set()
    for checkpoint in checkpointer.list(None):
        all_threads.add(checkpoint.config['configurable']['thread_id'])
    return all_threads

def delete_thread(thread_id):
    con.execute("DELETE FROM checkpoints WHERE thread_id = ?", (str(thread_id),))
    con.execute("DELETE FROM writes WHERE thread_id = ?", (str(thread_id),))
    con.commit()
