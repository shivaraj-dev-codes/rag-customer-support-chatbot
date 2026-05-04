import uuid
import streamlit as st
from dotenv import load_dotenv
from secrets_utils import setup_secrets
from src.db.database import init_db, get_session, ChatSession, ChatMessage
from src.rag.ingestion import process_uploaded_files
from src.rag.vectorstore import add_documents_to_pinecone
from src.rag.pipeline import answer_query

# Load .env FIRST before anything else
load_dotenv()

# Then setup secrets
setup_secrets()

st.set_page_config(
    page_title="RAG Support Chatbot", layout="wide", initial_sidebar_state="expanded"
)

# Initialize database
try:
    init_db()
except Exception as e:
    st.error(f"Database initialization failed: {e}")

# Generate or get session ID
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
    db = get_session()
    if db:
        new_session = ChatSession(id=st.session_state.session_id)
        db.add(new_session)
        db.commit()
        db.close()

if "messages" not in st.session_state:
    st.session_state.messages = []

# --- Sidebar for Admin/Document Upload ---
with st.sidebar:
    st.header("Admin Settings")
    st.markdown("Upload documents to knowledge base")

    uploaded_files = st.file_uploader(
        "Choose PDF or TXT files",
        type=["pdf", "txt"],
        accept_multiple_files=True
    )

    if st.button("Process & Upload Documents", icon=":material/upload:", width="stretch"):
        if uploaded_files:
            with st.spinner("Processing documents..."):
                try:
                    docs = process_uploaded_files(uploaded_files)
                    if docs:
                        num_docs = add_documents_to_pinecone(docs)
                        st.success(f"Successfully added {num_docs} chunks to the knowledge base!")
                    else:
                        st.warning("No text could be extracted from the files.")
                except Exception as e:
                    st.error(f"Error processing files: {str(e)}")
        else:
            st.warning("Please upload files first.")

# --- Main Chat UI ---
st.title("Customer Support AI")
st.markdown("Your intelligent RAG-powered support assistant.")

# Load chat history from DB on first run
if not st.session_state.messages:
    db = get_session()
    if db:
        history = (
            db.query(ChatMessage)
            .filter(ChatMessage.session_id == st.session_state.session_id)
            .order_by(ChatMessage.created_at)
            .all()
        )
        if history:
            st.session_state.messages = [
                {"role": msg.role, "content": msg.content} for msg in history
            ]
        db.close()

# Display chat messages
for message in st.session_state.messages:
    avatar = ":material/person:" if message["role"] == "user" else ":material/cognition_2:"
    with st.chat_message(message["role"], avatar=avatar):
        st.markdown(message["content"])

# Chat input
if prompt := st.chat_input("How can I help you today?"):
    with st.chat_message("user", avatar=":material/person:"):
        st.markdown(prompt)

    st.session_state.messages.append({"role": "user", "content": prompt})

    db = get_session()
    if db:
        try:
            user_msg = ChatMessage(
                session_id=st.session_state.session_id, role="user", content=prompt
            )
            db.add(user_msg)
            db.commit()
        except Exception as e:
            st.error(f"Error saving to DB: {e}")

    with st.chat_message("assistant", avatar=":material/cognition_2:"):
        with st.spinner("Thinking..."):
            try:
                response = answer_query(prompt)
                st.markdown(response)

                st.session_state.messages.append({"role": "assistant", "content": response})

                if db:
                    try:
                        bot_msg = ChatMessage(
                            session_id=st.session_state.session_id,
                            role="assistant",
                            content=response,
                        )
                        db.add(bot_msg)
                        db.commit()
                    except Exception as e:
                        st.error(f"Error saving to DB: {e}")
            except Exception as e:
                st.error(f"Error generating response: {str(e)}")

    if db:
        db.close()