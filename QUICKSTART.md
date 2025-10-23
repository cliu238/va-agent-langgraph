# Quick Start Guide

## Setup

1. **Install uv** (if not already installed):
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

2. **Create virtual environment and install dependencies**:
```bash
cd /Users/ericliu/projects5/agent
uv venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
uv pip install -e .
```

3. **Set up your API key**:
```bash
cp .env.example .env
# Edit .env and add your Anthropic API key
```

## Run Examples

### Basic Demo
Run the example script with predefined queries:
```bash
python examples/run_agent.py
```

### Interactive Mode
Chat with the agent:
```bash
python examples/run_agent.py --interactive
```

## Example Queries

Try asking the agent:
- "What information is in the WHO dataset?"
- "Read 10 sample records and summarize them"
- "Analyze 50 records and tell me the top causes of death"
- "What is the data quality like?"
- "Show me demographic statistics for 100 records"

## Using the Agent Programmatically

```python
from va_agent.agent import create_va_agent

# Create agent
agent = create_va_agent()

# Run with conversation persistence
config = {"configurable": {"thread_id": "my-session"}}
result = agent.invoke({
    "messages": [{"role": "user", "content": "Analyze the data"}]
}, config=config)

# Get response
print(result["messages"][-1].content)
```

## Tools Available to the Agent

1. **get_data_info()** - Dataset overview
2. **read_data_sample(num_rows)** - Read sample records
3. **get_column_list()** - List all columns
4. **analyze_va_data(num_records)** - Perform VA analysis
5. **get_demographic_summary(num_records)** - Demographic breakdown
6. **get_data_quality_report(num_records)** - Quality assessment

## Architecture

```
User Query
    ↓
LangGraph Agent (Claude)
    ↓
Tool Selection & Execution
    ↓
WHO Data Reader → VA Processor
    ↓
Results → Agent → Response
```

## Notes

- The agent uses Claude 3.5 Sonnet by default
- Conversation state is persisted using thread_id
- Analysis tools work with WHO 2016 format data
- For production VA algorithms, integrate with R packages (openVA, InSilicoVA)

## Troubleshooting

**API Key Issues:**
- Ensure ANTHROPIC_API_KEY is set in `.env` file
- Check that the key has proper permissions

**Data Access Issues:**
- Verify `Raw_to_CalibratedVA_input_pipeline/Data/all_WHO.csv` exists
- Check file permissions

**Import Errors:**
- Ensure you've installed with `uv pip install -e .`
- Activate the virtual environment
