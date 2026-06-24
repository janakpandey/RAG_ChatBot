import streamlit as st
import requests
import uuid

# ==================================
# FastAPI Backend URL
# ==================================
BACKEND_URL = "http://127.0.0.1:8000"

# ==================================
# Page Configuration
# ==================================
st.set_page_config(
    page_title="RAG PDF Chatbot",
    page_icon="📄",
    layout="wide"
)

st.title("📄 RAG PDF Chatbot")
st.write("Upload a PDF and chat with it.")

# ==================================
# Helper Functions
# ==================================
def fetch_history(thread_id: str):
    try:
        response = requests.get(
            f"{BACKEND_URL}/history/{thread_id}"
        )

        if response.status_code == 200:
            return response.json().get(
                "history",
                []
            )

    except Exception as e:
        st.error(
            f"Failed to fetch history: {e}"
        )

    return []


def create_thread(thread_id):
    try:
        requests.post(
            f"{BACKEND_URL}/thread/{thread_id}"
        )
    except:
        pass


def fetch_threads():
    try:
        response = requests.get(
            f"{BACKEND_URL}/threads"
        )

        if response.status_code == 200:
            return response.json().get(
                "threads",
                []
            )

    except:
        pass

    return []


def delete_thread(thread_id):

    try:
        response = requests.delete(
            f"{BACKEND_URL}/thread/{thread_id}"
        )

        print(response.status_code)
        print(response.text)

    except Exception as e:
        print("DELETE ERROR:", e)


# ==================================
# Session State
# ==================================
if "current_thread" not in st.session_state:

    threads = fetch_threads()

    if threads:
        st.session_state.current_thread = threads[0]

    else:
        new_thread = str(uuid.uuid4())

        create_thread(new_thread)

        st.session_state.current_thread = new_thread


if "pdf_uploaded" not in st.session_state:
    st.session_state.pdf_uploaded = False


# ==================================
# Sidebar
# ==================================
with st.sidebar:

    st.header("💬 Conversations")

    # ------------------------------
    # New Chat
    # ------------------------------
    if st.button("➕ New Chat"):

        new_thread = str(uuid.uuid4())

        create_thread(new_thread)

        st.session_state.current_thread = new_thread

        st.rerun()

    st.divider()

    # ------------------------------
    # Chat History
    # ------------------------------
    # ------------------------------
# Chat History
# ------------------------------
    st.subheader("Chat History")

    threads = fetch_threads()

    if not threads:
        st.info("No chats yet")

    for thread_id in threads:

        short_id = thread_id[:8]

        col1, col2 = st.columns([4, 1])

        with col1:

            if st.button(
                f"💬 Chat {short_id}",
                key=f"chat_{thread_id}"
            ):

                st.session_state.current_thread = thread_id

                st.rerun()

        with col2:

            if st.button(
                "🗑️",
                key=f"delete_{thread_id}"
            ):

                delete_thread(thread_id)

                # If current chat is deleted
                if (
                    st.session_state.current_thread
                    == thread_id
                ):

                    remaining_threads = [
                        t for t in fetch_threads()
                        if t != thread_id
                    ]

                    if remaining_threads:

                        st.session_state.current_thread = (
                            remaining_threads[0]
                        )

                    else:

                        new_thread = str(uuid.uuid4())

                        create_thread(new_thread)

                        st.session_state.current_thread = (
                            new_thread
                        )

                st.rerun()

    st.divider()

    st.success(
        f"Current Chat: {st.session_state.current_thread[:8]}"
    )

    st.divider()

    # ------------------------------
    # PDF Upload
    # ------------------------------
    st.header("📤 Upload PDF")

    uploaded_file = st.file_uploader(
        "Choose a PDF",
        type=["pdf"]
    )

    if uploaded_file is not None:

        if st.button("Process PDF"):

            with st.spinner("Processing PDF..."):

                files = {
                    "file": (
                        uploaded_file.name,
                        uploaded_file,
                        "application/pdf"
                    )
                }

                try:

                    response = requests.post(
                        f"{BACKEND_URL}/upload-pdf",
                        files=files
                    )

                    if response.status_code == 200:

                        data = response.json()

                        st.success(
                            "PDF processed successfully!"
                        )

                        st.info(
                            f"Chunks created: {data['chunks']}"
                        )

                        st.session_state.pdf_uploaded = True

                    else:
                        st.error(response.text)

                except Exception as e:

                    st.error(
                        f"Backend connection error:\n{e}"
                    )

# ==================================
# Current Thread History
# ==================================
current_thread = st.session_state.current_thread

messages = fetch_history(current_thread)

# ==================================
# Display Messages
# ==================================
for message in messages:

    with st.chat_message(
        message["role"]
    ):
        st.markdown(
            message["content"]
        )

# ==================================
# Chat Input
# ==================================
prompt = st.chat_input(
    "Ask a question about the uploaded PDF..."
)

if prompt:

    # Show user message instantly
    with st.chat_message("user"):
        st.markdown(prompt)

    # ------------------------------
    # Assistant Response
    # ------------------------------
    with st.chat_message(
        "assistant"
    ):

        try:

            response = requests.post(
                f"{BACKEND_URL}/chat",
                json={
                    "thread_id": current_thread,
                    "message": prompt
                },
                stream=True
            )

            if response.status_code == 200:

                def chunk_generator():

                    for chunk in response.iter_content(
                        chunk_size=None,
                        decode_unicode=True
                    ):

                        if chunk:
                            yield chunk

                answer = st.write_stream(
                    chunk_generator()
                )

            else:

                answer = (
                    f"Error: {response.text}"
                )

                st.markdown(answer)

        except Exception as e:

            answer = (
                f"Backend connection error:\n{e}"
            )

            st.markdown(answer)

    st.rerun()