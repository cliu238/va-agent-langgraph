"""
Streamlit Web UI for VA Agent

Users can access this via browser instead of running scripts.
Run with: streamlit run examples/streamlit_ui.py
"""

import streamlit as st
from pathlib import Path
from dotenv import load_dotenv

from va_agent.agent import create_va_agent

# Load environment variables
env_path = Path(__file__).parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

# Page config
st.set_page_config(
    page_title="VA Agent - Verbal Autopsy Analysis",
    page_icon="🏥",
    layout="wide"
)

# Title
st.title("🏥 Verbal Autopsy Analysis Agent")
st.markdown("Analyze WHO verbal autopsy data using AI")

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "agent" not in st.session_state:
    with st.spinner("Initializing agent..."):
        st.session_state.agent = create_va_agent()

# Sidebar with quick actions
with st.sidebar:
    st.header("Quick Actions")

    if st.button("📊 Dataset Overview", use_container_width=True):
        st.session_state.messages.append({
            "role": "user",
            "content": "What information is in the WHO dataset?"
        })

    if st.button("🔍 Read Sample Records", use_container_width=True):
        st.session_state.messages.append({
            "role": "user",
            "content": "Read a sample of 10 records"
        })

    if st.button("📈 Analyze 50 Records", use_container_width=True):
        st.session_state.messages.append({
            "role": "user",
            "content": "Analyze 50 records and show top causes of death"
        })

    if st.button("✅ Data Quality Report", use_container_width=True):
        st.session_state.messages.append({
            "role": "user",
            "content": "Generate a data quality report for 100 records"
        })

    st.divider()

    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.divider()

    st.subheader("About")
    st.markdown("""
    This agent can:
    - 📂 Read WHO VA data
    - 🔬 Analyze causes of death
    - 📊 Generate statistics
    - ✓ Assess data quality

    **Data Source:**
    ~18,929 verbal autopsy records
    """)

# Chat interface
chat_container = st.container()

# Display chat messages
with chat_container:
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

# Chat input
if prompt := st.chat_input("Ask about the WHO verbal autopsy data..."):
    # Add user message
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Display user message
    with st.chat_message("user"):
        st.markdown(prompt)

    # Get agent response
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            config = {"configurable": {"thread_id": "streamlit-session"}}

            result = st.session_state.agent.invoke(
                {"messages": [{"role": "user", "content": prompt}]},
                config=config
            )

            response = result["messages"][-1].content
            st.markdown(response)

    # Add assistant message
    st.session_state.messages.append({"role": "assistant", "content": response})

# Instructions at the bottom
if not st.session_state.messages:
    st.info("👋 Welcome! Use the quick actions in the sidebar or type a question below.")

    with st.expander("💡 Example Questions"):
        st.markdown("""
        **Dataset Exploration:**
        - What information can you tell me about the WHO dataset?
        - Read 5 sample records and summarize them
        - What is the data quality like?
        - Show me demographic statistics

        **Real COD Analysis (InSilicoVA Results):**
        - Show me the real cause of death analysis results for children under 5
        - What are the top causes of death for neonates based on real analysis?
        - What COD analysis results are available?
        - Compare the leading causes of death between children and neonates

        **Basic Analysis:**
        - Analyze 100 records and determine the top causes of death
        - How many neonatal deaths are in the first 500 records?
        """)
