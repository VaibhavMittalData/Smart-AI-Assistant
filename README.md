# 🤖 Smart AI Assistant

[![Python Version](https://img.shields.io/badge/python-3.9%20%7C%203.10%20%7C%203.11-blue.svg)](https://www.python.org/)
[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://streamlit.io/)
[![LangGraph](https://img.shields.io/badge/LangGraph-Agentic%20Framework-orange.svg)](https://github.com/langchain-ai/langgraph)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A modern, conversational AI companion featuring **agentic workflow execution**, **persistent session memory**, **real-time web search integration**, and **document-based Retrieval-Augmented Generation (RAG)**.

This assistant is powered by LangGraph, Streamlit, and the `llama-3.3-70b-versatile` model via Groq, providing exceptionally fast responses and intelligent tool utilization.

---

## 🌟 Key Features

*   **🧠 Persistent Conversation Memory**: Sessions are saved to an SQLite database (`chatbot.db`) allowing you to resume or delete previous chat threads at any time.
*   **📄 PDF Document Q&A (RAG)**: Upload any PDF via the sidebar. The system automatically splits, embeds, and indexes it into a local **Chroma DB** vector store to answer domain-specific questions.
*   **🔍 Real-Time Web Search**: Automatically queries the web using DuckDuckGo Search when needed to provide up-to-date information.
*   **🎨 Sleek Modern UI**: Custom glassmorphism-inspired accents, gradients, and micro-interactions built entirely on Streamlit.

---

## 🏗️ Technical Architecture

The core chatbot agent uses **LangGraph** to model the conversation loop as a state machine. Below is a conceptual view of how messages flow through the nodes:

```mermaid
graph TD
    START([START]) --> chat_node[💬 LLM chat_node]
    chat_node --> cond_check{🔍 Tool Call Needed?}
    cond_check -- Yes --> tools[🛠️ Tool Execution Node]
    tools --> chat_node
    cond_check -- No --> END([END])
    
    subgraph Tools Available
        tools_db[📄 Chroma Vector Store Search]
        tools_web[🌐 DuckDuckGo Web Search]
    end
    
    tools -.-> tools_db
    tools -.-> tools_web
```

---

## ⚡ Setup & Installation

Follow these steps to set up and run the Smart AI Assistant on your local machine.

### 1. Clone the Repository
```bash
git clone https://github.com/VaibhavMittalData/Smart-AI-Assistant.git
cd Smart-AI-Assistant
```

### 2. Install Dependencies
Install the required packages. Note that this command includes crucial packages that were missing from the default `requirements.txt`:
```bash
pip install -r requirements.txt langchain-groq langchain-community langchain-huggingface langchain-chroma sentence-transformers pypdf
```

### 3. Configure API Credentials
Create a `.env` file in the root directory:
```env
GROQ_API_KEY=your_groq_api_key_here
```
> ⚠️ **Note**: You can obtain a free API key from the [Groq Console](https://console.groq.com/).

---

## 🚀 Running the Application

To launch the Streamlit frontend, run:
```bash
streamlit run chatbot_frontend_with_database.py
```

The application will start in your default web browser (usually at `http://localhost:8501`).

---

## 🛠️ Built With

*   **Frontend**: [Streamlit](https://streamlit.io/)
*   **Agent Orchestration**: [LangGraph](https://github.com/langchain-ai/langgraph)
*   **Vector Database**: [Chroma DB](https://www.trychroma.com/)
*   **Embeddings**: [Hugging Face (`all-MiniLM-L6-v2`)](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2)
*   **LLM Provider**: [Groq](https://groq.com/) (running `llama-3.3-70b-versatile`)
*   **Search**: [DuckDuckGo API](https://pypi.org/project/duckduckgo-search/)
*   **Database Saver**: SQLite (`SqliteSaver`)
