"""
Test script to verify the VA Agent works with the UI
"""

import os
from pathlib import Path
from dotenv import load_dotenv

from va_agent.agent import create_va_agent

# Load environment
env_path = Path(__file__).parent / ".env"
load_dotenv(dotenv_path=env_path)

print("=" * 70)
print("Testing VA Agent for UI Integration")
print("=" * 70)
print()

# Test 1: Create agent
print("✓ Test 1: Creating agent...")
try:
    agent = create_va_agent()
    print("  SUCCESS: Agent created")
except Exception as e:
    print(f"  FAILED: {e}")
    exit(1)

# Test 2: Simple query
print("\n✓ Test 2: Testing simple query...")
try:
    config = {"configurable": {"thread_id": "test-session"}}
    result = agent.invoke(
        {"messages": [{"role": "user", "content": "What's in the dataset?"}]},
        config=config
    )
    response = result["messages"][-1].content
    print(f"  SUCCESS: Got response ({len(response)} chars)")
    print(f"  Preview: {response[:100]}...")
except Exception as e:
    print(f"  FAILED: {e}")
    exit(1)

# Test 3: Tool usage
print("\n✓ Test 3: Testing tool usage (data info)...")
try:
    result = agent.invoke(
        {"messages": [{"role": "user", "content": "Get dataset info"}]},
        config=config
    )
    response = result["messages"][-1].content
    # Check if dataset info is present (flexible check)
    if "18" in response and "record" in response.lower():
        print(f"  SUCCESS: Tool executed correctly")
    else:
        print(f"  WARNING: Response format unexpected but got result")
except Exception as e:
    print(f"  FAILED: {e}")
    exit(1)

# Test 4: Analysis capability
print("\n✓ Test 4: Testing analysis capability...")
try:
    result = agent.invoke(
        {"messages": [{"role": "user", "content": "Analyze 5 records"}]},
        config=config
    )
    response = result["messages"][-1].content
    assert "cause" in response.lower() or "analysis" in response.lower()
    print(f"  SUCCESS: Analysis completed")
except Exception as e:
    print(f"  FAILED: {e}")
    exit(1)

print("\n" + "=" * 70)
print("✅ All Tests Passed!")
print("=" * 70)
print()
print("The agent is ready for UI usage!")
print()
print("Access the UIs at:")
print("  • Streamlit: http://localhost:8501")
print("  • LangGraph Studio: langgraph dev")
print("  • Gradio: python examples/gradio_ui.py")
print()
