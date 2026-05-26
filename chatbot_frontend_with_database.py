import streamlit as st

# Configure page before any other st components
st.set_page_config(page_title="AI Chatbot", page_icon="🤖", layout="wide")

from chatbot_backend_with_database import chatbot,retrive_all_threads,delete_thread,process_pdf
from langchain_core.messages import HumanMessage,AIMessage
import uuid
import os
import tempfile

def inject_custom_css():
    st.markdown("""
<style>
    /* Hide the default Streamlit footer */
    footer {visibility: hidden;}
    /* Custom Title */
    .title-text {
        background: -webkit-linear-gradient(45deg, #FF6B6B, #4ECDC4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 3em;
        font-weight: bold;
        text-align: center;
        padding-bottom: 20px;
    }
    /* Buttons */
    .stButton>button {
        border-radius: 8px;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        border-color: #4ECDC4;
        color: #4ECDC4;
    }
</style>
""", unsafe_allow_html=True)

# Inject the styles
inject_custom_css()

def generate_thread_id():
    thread_id = uuid.uuid4()
    return thread_id

def reset_chat():
    thread_id = generate_thread_id()
    st.session_state['thread_id'] = thread_id
    add_thread(st.session_state['thread_id'])
    st.session_state['message_history'] = []

def add_thread(thread_id):
    if thread_id not in st.session_state['chat_threads']:
        st.session_state['chat_threads'].append(thread_id)

def load_conversation(thread_id):
    state = chatbot.get_state(config={'configurable': {'thread_id': thread_id}})
    return state.values.get('messages', [])

if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []

if 'thread_id' not in st.session_state:
    st.session_state['thread_id'] = generate_thread_id()

if 'chat_threads' not in st.session_state:
    st.session_state['chat_threads'] = list(retrive_all_threads())

add_thread(st.session_state['thread_id'])

st.markdown("<div class='title-text'>✨ Smart AI Assistant</div>", unsafe_allow_html=True)

st.sidebar.markdown("<h2 style='text-align: center; color: #4ECDC4;'>🤖 AI Conversational Agent</h2>", unsafe_allow_html=True)
st.sidebar.divider()

if st.sidebar.button('➕ New Chat', use_container_width=True):
    reset_chat()

st.sidebar.divider()
st.sidebar.markdown("<h3 style='color: #666;'>📄 Document Q&A</h3>", unsafe_allow_html=True)
uploaded_file = st.sidebar.file_uploader("Upload PDF to Chat", type=["pdf"])
if uploaded_file is not None:
    if st.session_state.get('last_uploaded_file') != uploaded_file.name:
        with st.sidebar.status("Processing PDF for RAG..."):
            with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
                tmp_file.write(uploaded_file.getvalue())
                tmp_path = tmp_file.name
            
            res = process_pdf(tmp_path)
            st.session_state['last_uploaded_file'] = uploaded_file.name
            os.remove(tmp_path)
            st.success("PDF Digested! Ready to query. ✅")
    else:
        st.sidebar.success("PDF Digested! Ready to query. ✅")

st.sidebar.divider()
st.sidebar.markdown("<h3 style='color: #666;'>💬 My Conversations</h3>", unsafe_allow_html=True)
st.sidebar.divider()

for thread_id in list(st.session_state['chat_threads'])[::-1]:
    col1, col2 = st.sidebar.columns([0.8, 0.2])
    with col1:
        if st.button(str(thread_id), use_container_width=True, key=f"load_{thread_id}"):
            st.session_state['thread_id'] = thread_id
            messages = load_conversation(thread_id)

            temp_messages = []
            for msg in messages:
                if isinstance(msg, HumanMessage):
                    role='user'
                else:
                    role='assistant'
                temp_messages.append({'role': role, 'content': msg.content})

            st.session_state['message_history'] = temp_messages
    with col2:
        if st.button("🗑️", key=f"del_{thread_id}"):
            delete_thread(thread_id)
            st.session_state['chat_threads'].remove(thread_id)
            if st.session_state['thread_id'] == thread_id:
                reset_chat()
            st.rerun()

for message in st.session_state['message_history']:
    avatar = "👤" if message['role'] == "user" else "🤖"
    with st.chat_message(message['role'], avatar=avatar):
        st.markdown(message['content'])

user_input = st.chat_input('Type your message here...')

if user_input:

    st.session_state['message_history'].append({'role': 'user', 'content': user_input})
    with st.chat_message('user', avatar="👤"):
        st.markdown(user_input)
        
    CONFIG = {
        "configurable": {"thread_id": st.session_state["thread_id"]},
        "metadata": {
            "thread_id": st.session_state["thread_id"]
        },
        "run_name": "chat_turn",
    }

    with st.chat_message("assistant", avatar="🤖"):
        def ai_only_stream():
            for message_chunk, metadata in chatbot.stream(
                {"messages": [HumanMessage(content=user_input)]},
                config=CONFIG,
                stream_mode="messages"
            ):
                if isinstance(message_chunk, AIMessage):
                    # yield only assistant tokens
                    yield message_chunk.content

    ai_message = st.write_stream(ai_only_stream())

    st.session_state['message_history'].append({'role': 'assistant', 'content': ai_message})