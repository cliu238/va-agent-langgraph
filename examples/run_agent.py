#!/usr/bin/env python3
"""
Example script demonstrating the VA Agent usage.

This script shows how to use the LangGraph-based agent for verbal autopsy analysis.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

from va_agent.agent import create_va_agent


def main() -> None:
    """Run the VA agent with example queries."""
    # Load environment variables (for ANTHROPIC_API_KEY)
    # Look for .env in parent directory
    env_path = Path(__file__).parent.parent / ".env"
    load_dotenv(dotenv_path=env_path)

    # Check for API key
    if not os.getenv("ANTHROPIC_API_KEY"):
        print("Warning: ANTHROPIC_API_KEY not found in environment")
        print(f"Looked for .env at: {env_path}")
        print("Please set it in a .env file or as an environment variable")
        return

    print("=" * 70)
    print("VA Agent - Verbal Autopsy Analysis with LangGraph")
    print("=" * 70)
    print()

    # Create the agent
    print("Creating VA agent...")
    agent = create_va_agent()

    # Configuration for conversation persistence
    config = {"configurable": {"thread_id": "demo-session-1"}}

    # Example queries
    queries = [
        "What information can you tell me about the WHO verbal autopsy dataset?",
        "Read a sample of 5 records and tell me what you find",
        "Analyze 20 records and tell me the top causes of death",
        "What is the data quality like for this dataset?"
    ]

    print("\nRunning example queries...\n")

    for i, query in enumerate(queries, 1):
        print(f"\n{'=' * 70}")
        print(f"Query {i}: {query}")
        print('=' * 70)

        # Invoke the agent
        result = agent.invoke(
            {"messages": [{"role": "user", "content": query}]},
            config=config
        )

        # Print the response
        last_message = result["messages"][-1]
        print(f"\nAgent Response:")
        print(f"{last_message.content}")
        print()

    print("\n" + "=" * 70)
    print("Demo completed!")
    print("=" * 70)


def interactive_mode() -> None:
    """Run the agent in interactive mode."""
    env_path = Path(__file__).parent.parent / ".env"
    load_dotenv(dotenv_path=env_path)

    if not os.getenv("ANTHROPIC_API_KEY"):
        print("Error: ANTHROPIC_API_KEY not found")
        return

    print("=" * 70)
    print("VA Agent - Interactive Mode")
    print("=" * 70)
    print("Type 'quit' or 'exit' to end the session")
    print()

    agent = create_va_agent()
    config = {"configurable": {"thread_id": "interactive-session"}}

    while True:
        try:
            user_input = input("\nYou: ").strip()

            if user_input.lower() in ["quit", "exit"]:
                print("Goodbye!")
                break

            if not user_input:
                continue

            result = agent.invoke(
                {"messages": [{"role": "user", "content": user_input}]},
                config=config
            )

            last_message = result["messages"][-1]
            print(f"\nAgent: {last_message.content}")

        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"\nError: {e}")


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "--interactive":
        interactive_mode()
    else:
        main()
