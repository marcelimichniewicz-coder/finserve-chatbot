import streamlit as st
from chatbot import get_response

st.set_page_config(
    page_title="FinServe Client Support",
    page_icon="💬",
    layout="centered",
)

# --- Header ---
st.title("💬 FinServe Client Support")
st.caption(
    "AI-powered support assistant — available 24/7. "
    "For urgent matters, call +48 22 000 1234 (Mon–Fri, 8:00–18:00)."
)
st.divider()

# --- Session state: store conversation history ---
if "messages" not in st.session_state:
    st.session_state.messages = []
if "history_for_api" not in st.session_state:
    st.session_state.history_for_api = []
if "escalated" not in st.session_state:
    st.session_state.escalated = False

# --- Render existing messages ---
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("sources"):
            with st.expander("📚 Knowledge sources used", expanded=False):
                for source in msg["sources"]:
                    st.markdown(f"- {source}")
        if msg.get("escalated"):
            st.warning("🔔 This conversation has been flagged for a human agent.")

# --- Suggested questions (shown only at start) ---
if not st.session_state.messages:
    st.markdown("**Try asking:**")
    suggestions = [
        "How do I check my application status?",
        "What documents do I need to apply for an SME loan?",
        "Can I repay my loan early without a fee?",
        "What are the interest rates for retail clients?",
    ]
    cols = st.columns(2)
    for i, suggestion in enumerate(suggestions):
        if cols[i % 2].button(suggestion, use_container_width=True):
            st.session_state.pending_question = suggestion

# --- Handle suggested question click ---
pending = st.session_state.pop("pending_question", None)

# --- Chat input ---
user_input = st.chat_input("Type your question here...")
question = pending or user_input

if question and not st.session_state.escalated:
    # Display user message
    with st.chat_message("user"):
        st.markdown(question)
    st.session_state.messages.append({"role": "user", "content": question})

    # Get response
    with st.chat_message("assistant"):
        with st.spinner("Looking up FinServe policies..."):
            result = get_response(question, st.session_state.history_for_api)

        st.markdown(result["answer"])

        if result["sources"]:
            with st.expander("📚 Knowledge sources used", expanded=False):
                for source in result["sources"]:
                    st.markdown(f"- {source}")

        if result["escalated"]:
            st.warning("🔔 This conversation has been flagged for a human agent.")
            st.session_state.escalated = True

    # Update history
    st.session_state.messages.append({
        "role": "assistant",
        "content": result["answer"],
        "sources": result["sources"],
        "escalated": result["escalated"],
    })
    st.session_state.history_for_api.append({"role": "user", "content": question})
    st.session_state.history_for_api.append({"role": "assistant", "content": result["answer"]})

elif question and st.session_state.escalated:
    st.info("This conversation has been handed to a human agent. Please wait for their response or contact us directly.")

# --- Sidebar ---
with st.sidebar:
    st.header("About this demo")
    st.markdown("""
    This is a proof-of-concept AI support chatbot for FinServe, built using:
    
    - **Claude** (Anthropic) — LLM for answer generation
    - **RAG pattern** — answers grounded in FinServe's knowledge base
    - **Streamlit** — web interface
    
    **How it works:**
    1. Your question is matched against FinServe's knowledge base
    2. Relevant policy entries are retrieved
    3. Claude generates an answer based only on those entries
    4. Complex or sensitive queries are escalated to a human agent
    """)
    st.divider()
    if st.button("🔄 Reset conversation"):
        st.session_state.messages = []
        st.session_state.history_for_api = []
        st.session_state.escalated = False
        st.rerun()
