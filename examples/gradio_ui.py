"""
Gradio Web UI for VA Agent

Users can access this via browser with a shareable link.
Run with: python examples/gradio_ui.py
"""

import gradio as gr
from pathlib import Path
from dotenv import load_dotenv

from va_agent.agent import create_va_agent

# Load environment variables
env_path = Path(__file__).parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

# Initialize agent
print("Initializing VA Agent...")
agent = create_va_agent()
config = {"configurable": {"thread_id": "gradio-session"}}

def chat(message: str, history: list) -> str:
    """Handle chat interaction with the agent.

    Args:
        message: User's message
        history: Chat history (list of tuples)

    Returns:
        Agent's response
    """
    try:
        result = agent.invoke(
            {"messages": [{"role": "user", "content": message}]},
            config=config
        )

        response = result["messages"][-1].content
        return response

    except Exception as e:
        return f"Error: {str(e)}"

# Create Gradio interface
with gr.Blocks(title="VA Agent - Verbal Autopsy Analysis", theme=gr.themes.Soft()) as demo:
    gr.Markdown("""
    # 🏥 Verbal Autopsy Analysis Agent

    Analyze WHO verbal autopsy data using AI-powered tools.
    Ask questions about the dataset or request analysis.
    """)

    with gr.Row():
        with gr.Column(scale=3):
            chatbot = gr.Chatbot(
                height=500,
                label="Chat with VA Agent",
                bubble_full_width=False
            )

            msg = gr.Textbox(
                label="Your Question",
                placeholder="Ask about WHO verbal autopsy data...",
                lines=2
            )

            with gr.Row():
                submit = gr.Button("Send", variant="primary")
                clear = gr.Button("Clear Chat")

        with gr.Column(scale=1):
            gr.Markdown("### Quick Actions")

            info_btn = gr.Button("📊 Dataset Overview", size="sm")
            sample_btn = gr.Button("🔍 Read Sample", size="sm")
            analyze_btn = gr.Button("📈 Analyze Records", size="sm")
            quality_btn = gr.Button("✅ Quality Report", size="sm")

            gr.Markdown("---")

            gr.Markdown("""
            ### About This Tool

            **Data Source:**
            - 18,929 VA records
            - WHO 2016 format
            - 550+ fields per record

            **Capabilities:**
            - Data exploration
            - Cause-of-death analysis
            - Quality assessment
            - Statistical summaries
            """)

    gr.Markdown("""
    ---
    ### 💡 Example Questions
    - What information is in the WHO dataset?
    - Read 10 sample records and summarize them
    - Analyze 50 records and show top causes of death
    - Generate a data quality report
    - Show demographic statistics for 100 records
    """)

    # Event handlers
    def user_submit(user_message, history):
        return "", history + [[user_message, None]]

    def bot_response(history):
        user_message = history[-1][0]
        bot_message = chat(user_message, history[:-1])
        history[-1][1] = bot_message
        return history

    # Connect events
    msg.submit(user_submit, [msg, chatbot], [msg, chatbot], queue=False).then(
        bot_response, chatbot, chatbot
    )
    submit.click(user_submit, [msg, chatbot], [msg, chatbot], queue=False).then(
        bot_response, chatbot, chatbot
    )
    clear.click(lambda: None, None, chatbot, queue=False)

    # Quick action buttons
    info_btn.click(
        lambda: ("What information is in the WHO dataset?", []),
        None,
        [msg, chatbot]
    )
    sample_btn.click(
        lambda: ("Read a sample of 10 records", []),
        None,
        [msg, chatbot]
    )
    analyze_btn.click(
        lambda: ("Analyze 50 records and show top causes of death", []),
        None,
        [msg, chatbot]
    )
    quality_btn.click(
        lambda: ("Generate a data quality report for 100 records", []),
        None,
        [msg, chatbot]
    )

# Launch the app
if __name__ == "__main__":
    print("\n" + "="*70)
    print("Starting VA Agent Gradio Interface")
    print("="*70)

    demo.launch(
        server_name="0.0.0.0",  # Allow external access
        server_port=7860,
        share=False,  # Set to True for public Gradio link
        show_error=True
    )
