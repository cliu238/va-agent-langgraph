# VA Agent - Verbal Autopsy Analysis Agent

A LangGraph-based intelligent agent for analyzing WHO verbal autopsy data. This agent uses Claude AI with tool-calling capabilities to read, analyze, and provide insights from WHO 2016 format verbal autopsy interviews.

## Overview

This project demonstrates:
- **LangGraph Architecture**: Multi-agent workflow using state graphs
- **Tool Integration**: 6 specialized tools for VA data access and analysis
- **Conversational AI**: Stateful conversations with memory persistence
- **Data Processing**: Python implementation inspired by R's openVA/InSilicoVA

## Features

- ✅ Read and validate WHO verbal autopsy CSV data (~18,929 records)
- ✅ Python implementation of VA data processing pipeline
- ✅ LangGraph-based agent with intelligent tool selection
- ✅ Conversational interface with context persistence
- ✅ Data quality assessment and demographic analysis
- ✅ **Real cause-of-death analysis** using InSilicoVA from COMSA dataset
- ✅ Access to validated COD results for 4,008 deaths (2,815 children + 1,193 neonates)

## Quick Start

See [QUICKSTART.md](QUICKSTART.md) for detailed setup instructions.

### 1. Install Dependencies

```bash
# Install uv package manager
curl -LsSf https://astral.sh/uv/install.sh | sh

# Setup project
uv venv
source .venv/bin/activate
uv pip install -e .
```

### 2. Configure API Key

```bash
cp .env.example .env
# Edit .env and add: ANTHROPIC_API_KEY=your_key_here
```

### 3. Run Example

```bash
# Automated demo
python examples/run_agent.py

# Interactive mode
python examples/run_agent.py --interactive
```

## 🎨 User Interface Options

Instead of running Python scripts, users can interact with the agent through **4 different UIs**:

### Option 1: LangGraph Studio (Built-in UI) ⭐ Recommended
```bash
pip install -U "langgraph-cli[inmem]"
langgraph dev  # Opens UI at http://localhost:2024
```

### Option 2: Streamlit Web UI
```bash
uv pip install -e ".[ui]"
streamlit run examples/streamlit_ui.py
```
Access at http://localhost:8501

### Option 3: Gradio Web UI
```bash
uv pip install -e ".[ui]"
python examples/gradio_ui.py
```
Access at http://localhost:7860

### Option 4: React Web Application
See `examples/web_ui_example.tsx` and [UI_OPTIONS.md](UI_OPTIONS.md) for full setup.

📖 **See [UI_OPTIONS.md](UI_OPTIONS.md) for detailed UI guide with screenshots and deployment options.**

## Architecture

```
┌─────────────────────────────────────────────────────┐
│                   User Query                        │
└──────────────────┬──────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────┐
│            LangGraph Agent (Claude)                 │
│  ┌───────────────────────────────────────────────┐ │
│  │ State Graph with Memory (MemorySaver)         │ │
│  │  • Messages history                            │ │
│  │  • Conversation context                        │ │
│  │  • Analysis tracking                           │ │
│  └───────────────────────────────────────────────┘ │
└──────────────────┬──────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────┐
│              Tool Selection & Execution             │
│  • get_data_info()                                  │
│  • read_data_sample(num_rows)                       │
│  • analyze_va_data(num_records)                     │
│  • get_demographic_summary()                        │
│  • get_data_quality_report()                        │
│  • get_column_list()                                │
│  • get_cod_analysis_info()           [NEW]         │
│  • get_real_cod_results(age_group)   [NEW]         │
└──────────────────┬──────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────┐
│           Data & Analysis Layer                     │
│  ┌──────────────────┐  ┌──────────────────┐        │
│  │  WHODataReader   │  │   VAProcessor    │        │
│  │  • CSV reading   │  │  • Validation    │        │
│  │  • Data access   │  │  • Analysis      │        │
│  │  • Subsetting    │  │  • Statistics    │        │
│  └──────────────────┘  └──────────────────┘        │
│  ┌──────────────────┐                               │
│  │   CODReader      │  [NEW]                        │
│  │  • Rdata access  │                               │
│  │  • InSilicoVA    │                               │
│  │  • CSMF extract  │                               │
│  └──────────────────┘                               │
└──────────────────┬──────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────┐
│         WHO Dataset (all_WHO.csv)                   │
│         18,929 verbal autopsy records               │
└─────────────────────────────────────────────────────┘
```

## Data Sources

### 1. Raw VA Interview Data
- **Location**: `Raw_to_CalibratedVA_input_pipeline/Data/all_WHO.csv`
- **Format**: WHO 2016 verbal autopsy specification
- **Size**: ~18,929 death records with 600+ fields each
- **Content**: Demographic data, symptom indicators, interview metadata

### 2. Real COD Analysis Results ✨
- **Location**: `Raw_to_CalibratedVA_input_pipeline/Data/openVA_comsa.Rdata`
- **Format**: R data file with InSilicoVA and InterVA5 results
- **Size**: 16 MB
- **Content**:
  - InSilicoVA results for children under 5 (2,815 deaths)
  - InSilicoVA results for neonates (1,193 deaths)
  - Cause-Specific Mortality Fractions (CSMF) for 61 possible causes
  - Individual-level COD probabilities
  - Bayesian MCMC analysis (10,000 iterations)

## Inspiration from R Script

This Python implementation is inspired by `test_insilico_only.R`, which:
1. Reads WHO format VA data
2. Converts using CrossVA (`odk2openVA_v151`)
3. Runs InSilicoVA algorithm for cause-of-death determination
4. Tests data tolerance and preprocessing requirements

## Project Structure

```
agent/
├── src/va_agent/           # Main package
│   ├── data/              # Data access (WHODataReader)
│   ├── analysis/          # VA processing (VAProcessor)
│   └── agent/             # LangGraph agent + tools
├── examples/              # Usage examples
├── Raw_to_CalibratedVA_input_pipeline/  # Original R pipeline
└── docs/                  # Documentation
```

See [ORGANIZATION.md](ORGANIZATION.md) for detailed structure.

## Usage Examples

### Programmatic Usage

```python
from va_agent.agent import create_va_agent

# Create agent with memory
agent = create_va_agent()

# Configure session
config = {"configurable": {"thread_id": "session-1"}}

# Ask questions
result = agent.invoke({
    "messages": [{"role": "user", "content": "What's in the WHO dataset?"}]
}, config=config)

# Continue conversation in same session
result = agent.invoke({
    "messages": [{"role": "user", "content": "Analyze 50 records"}]
}, config=config)
```

### Available Tools

The agent automatically selects from these tools:

| Tool | Description |
|------|-------------|
| `get_data_info()` | Dataset overview (size, columns, format) |
| `read_data_sample(n)` | Read sample records |
| `get_column_list()` | List all field names |
| `analyze_va_data(n)` | Run VA analysis on n records |
| `get_demographic_summary(n)` | Age/gender breakdown |
| `get_data_quality_report(n)` | Completeness metrics |

## Development

### Running Tests

```bash
uv pip install -e ".[dev]"
pytest
```

### Code Quality

```bash
# Linting
ruff check .

# Type checking
mypy src/
```

## Future Enhancements

- [ ] Integration with real VA algorithms (InSilicoVA, InterVA5 via rpy2)
- [ ] Support for other VA data formats (PHMRC, IHME)
- [ ] Export results to various formats (JSON, CSV, PDF reports)
- [ ] Visualization tools for cause-of-death distributions
- [ ] Batch processing capabilities
- [ ] Web interface using Streamlit or Gradio

## References

- **LangGraph**: https://langchain-ai.github.io/langgraph/
- **WHO VA Standards**: https://www.who.int/standards/classifications/other-classifications/verbal-autopsy-standards-ascertaining-and-attributing-causes-of-death-tool
- **openVA**: https://cran.r-project.org/package=openVA
- **InSilicoVA**: https://cran.r-project.org/package=InSilicoVA

## License

See project LICENSE file.

## Contributing

Contributions welcome! See [ORGANIZATION.md](ORGANIZATION.md) for coding standards.
