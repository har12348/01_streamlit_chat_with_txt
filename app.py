import streamlit as st
import openai
import os

# --- Streamlit App Config ---
st.set_page_config(page_title="Chat with your TXT Document", page_icon="📄", layout="wide")

# --- Helper Functions ---

@st.cache_data(show_spinner=False)
def load_txt(file) -> str:
    return file.read().decode("utf-8")

@st.cache_resource(show_spinner=False)
def get_openai_client(api_key):
    return openai.OpenAI(api_key=api_key)

def get_context_memory():
    if "context_memory" not in st.session_state:
        st.session_state.context_memory = []
    return st.session_state.context_memory

def save_context():
    st.session_state.saved_context = st.session_state.get("messages", []).copy()

def restore_context():
    if "saved_context" in st.session_state:
        st.session_state.messages = st.session_state.saved_context.copy()
        st.success("Context restored!")

# --- Sidebar: API Key & File Upload ---
with st.sidebar:
    st.title("📄 Chat with TXT Doc")
    api_key = st.text_input("Enter your OpenAI API Key", type="password")
    uploaded_file = st.file_uploader("Upload a .txt file", type=["txt"])
    st.markdown("---")
    if st.button("💾 Save Context"):
        save_context()
        st.success("Context saved!")
    if st.button("🔙 Restore Context"):
        restore_context()

# --- Main App ---
st.title("Chat with your TXT Document Using Codanics application 🤖")
st.markdown(
    """
    1. **Upload** a `.txt` document from the sidebar.<br>
    2. **Enter** your OpenAI API key.<br>
    3. **Chat** with your document below.<br>
    """, unsafe_allow_html=True
)

if not api_key:
    st.warning("Please enter your OpenAI API key in the sidebar.")
    st.stop()

if not uploaded_file:
    st.info("Please upload a .txt document to begin.")
    st.stop()

# --- Load Document ---
document_text = load_txt(uploaded_file)

# --- Initialize OpenAI Client ---
client = get_openai_client(api_key)

# --- Session State for Chat ---
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "system", "content": f"You are a helpful assistant. The user uploaded the following document:\n\n{document_text}"}
    ]

# --- Chat Interface ---
st.subheader("💬 Chat")
for msg in st.session_state.messages[1:]:
    if msg["role"] == "user":
        st.chat_message("user").write(msg["content"])
    else:
        st.chat_message("assistant").write(msg["content"])

user_input = st.chat_input("Ask something about your document...")

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.spinner("Generating answer..."):
        try:
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=st.session_state.messages,
                max_tokens=512,
                temperature=0.2,
                stream=True  # Stream for faster perceived response
            )
            answer = ""
            msg_placeholder = st.chat_message("assistant").empty()
            for chunk in response:
                delta = getattr(chunk.choices[0].delta, "content", "")
                answer += delta or ""
                msg_placeholder.write(answer)
            st.session_state.messages.append({"role": "assistant", "content": answer})
        except Exception as e:
            st.error(f"Error: {e}")

# --- Optionally show document ---
with st.expander("📄 Show Uploaded Document"):
    st.code(document_text, language="text")


