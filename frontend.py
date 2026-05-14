import streamlit as st
import requests

# ---------------- PAGE CONFIG ----------------
st.set_page_config(page_title="PDF Chatbot", layout="wide")

st.title("📄 PDF Chatbot (RAG System)")

# ---------------- SESSION STATE ----------------
if "messages" not in st.session_state:
    st.session_state.messages = []

if "pdf_uploaded" not in st.session_state:
    st.session_state.pdf_uploaded = False


# ---------------- SIDEBAR (UPLOAD PDF) ----------------
with st.sidebar:
    st.header("📁 Upload PDF")

    uploaded_file = st.file_uploader("Choose a PDF", type=["pdf"])

    if uploaded_file:

        if st.button("Upload to Server"):

            with st.spinner("Uploading PDF..."):

                files = {
                    "file": (
                        uploaded_file.name,
                        uploaded_file,
                        "application/pdf"
                    )
                }

                response = requests.post(
                    "http://127.0.0.1:8000/upload-pdf",
                    files=files
                )

            if response.status_code == 200:
                st.success("PDF uploaded successfully ✅")
                st.session_state.pdf_uploaded = True
            else:
                st.error("Upload failed ❌")


# ---------------- MAIN CHAT AREA ----------------

st.subheader("💬 Chat with your PDF")

# Show chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])


# Chat input
question = st.chat_input("Ask something from your PDF...")

if question:

    if not st.session_state.pdf_uploaded:
        st.warning("Please upload a PDF first in the sidebar.")
        st.stop()

    # Show user message
    st.session_state.messages.append(
        {"role": "user", "content": question}
    )

    with st.chat_message("user"):
        st.write(question)

    # Call backend
    with st.chat_message("assistant"):

        with st.spinner("Thinking... 🤔"):

            response = requests.post(
                "http://127.0.0.1:8000/ask-question",
                params={"query": question}
            )

            if response.status_code == 200:
                answer = response.json()["answer"]
            else:
                answer = "Error getting response from server."

            st.write(answer)

    # Save assistant message
    st.session_state.messages.append(
        {"role": "assistant", "content": answer}
    )