"""LangGraph agent definition for verbal autopsy analysis."""

from typing import Annotated, Literal

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import BaseMessage
from typing_extensions import TypedDict

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition

from .tools import TOOLS


class AgentState(TypedDict):
    """State for the VA agent.

    Tracks conversation messages and analysis results.
    """

    messages: Annotated[list[BaseMessage], add_messages]
    analysis_count: int  # Track how many analyses have been run


def create_agent_node(llm_with_tools: ChatAnthropic) -> callable:
    """Create the agent node function.

    Args:
        llm_with_tools: LLM with tools bound

    Returns:
        Callable agent node function
    """

    def agent(state: AgentState) -> dict:
        """Agent node that calls the LLM with tools.

        Args:
            state: Current agent state

        Returns:
            Updated state with new message
        """
        response = llm_with_tools.invoke(state["messages"])
        return {"messages": [response]}

    return agent


def should_continue(state: AgentState) -> Literal["tools", END]:
    """Determine if we should continue to tools or end.

    Args:
        state: Current agent state

    Returns:
        "tools" if the last message has tool calls, END otherwise
    """
    messages = state["messages"]
    last_message = messages[-1]

    # Check if the last message has tool calls
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "tools"

    return END


def create_va_agent(
    model: str = "claude-3-5-sonnet-20241022",
    api_key: str | None = None
) -> StateGraph:
    """Create a LangGraph agent for verbal autopsy analysis.

    The agent has access to tools for:
    - Reading WHO format verbal autopsy data
    - Analyzing cause-of-death patterns
    - Generating demographic summaries
    - Assessing data quality

    Args:
        model: Anthropic model to use (default: claude-3-5-sonnet-20241022)
        api_key: Anthropic API key (if None, reads from ANTHROPIC_API_KEY env var)

    Returns:
        Compiled LangGraph agent

    Example:
        >>> agent = create_va_agent()
        >>> config = {"configurable": {"thread_id": "session-1"}}
        >>> result = agent.invoke({
        ...     "messages": [{"role": "user", "content": "Analyze the WHO data"}]
        ... }, config=config)
    """
    # Initialize the LLM
    # If api_key is None, ChatAnthropic will read from ANTHROPIC_API_KEY env var
    llm_kwargs = {"model": model, "temperature": 0}
    if api_key is not None:
        llm_kwargs["api_key"] = api_key
    llm = ChatAnthropic(**llm_kwargs)

    # Bind tools to the LLM
    llm_with_tools = llm.bind_tools(TOOLS)

    # Create the state graph
    graph_builder = StateGraph(AgentState)

    # Add nodes
    agent_node = create_agent_node(llm_with_tools)
    graph_builder.add_node("agent", agent_node)

    # Add tool node
    tool_node = ToolNode(tools=TOOLS)
    graph_builder.add_node("tools", tool_node)

    # Define edges
    graph_builder.add_edge(START, "agent")

    # Add conditional edges from agent
    graph_builder.add_conditional_edges(
        "agent",
        should_continue,
        {
            "tools": "tools",
            END: END
        }
    )

    # After tools, return to agent
    graph_builder.add_edge("tools", "agent")

    # Compile with memory for conversation persistence
    memory = MemorySaver()
    graph = graph_builder.compile(checkpointer=memory)

    return graph


def create_va_agent_simple(
    model: str = "claude-3-5-sonnet-20241022",
    api_key: str | None = None
) -> StateGraph:
    """Create a simpler VA agent without checkpointing (for quick tests).

    Args:
        model: Anthropic model to use
        api_key: Anthropic API key

    Returns:
        Compiled LangGraph agent without memory
    """
    llm_kwargs = {"model": model, "temperature": 0}
    if api_key is not None:
        llm_kwargs["api_key"] = api_key
    llm = ChatAnthropic(**llm_kwargs)
    llm_with_tools = llm.bind_tools(TOOLS)

    graph_builder = StateGraph(AgentState)
    agent_node = create_agent_node(llm_with_tools)
    graph_builder.add_node("agent", agent_node)

    tool_node = ToolNode(tools=TOOLS)
    graph_builder.add_node("tools", tool_node)

    graph_builder.add_edge(START, "agent")
    graph_builder.add_conditional_edges(
        "agent",
        should_continue,
        {
            "tools": "tools",
            END: END
        }
    )
    graph_builder.add_edge("tools", "agent")

    # Compile without checkpointer
    graph = graph_builder.compile()

    return graph
