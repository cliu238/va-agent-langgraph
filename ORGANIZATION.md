# Project Organization

## Directory Structure

```
agent/
├── ORGANIZATION.md           # This file - project structure documentation
├── README.md                 # Project overview and usage
├── pyproject.toml           # Python dependencies (uv)
├── .python-version          # Python version
├── src/                     # Source code
│   └── va_agent/           # Main package
│       ├── __init__.py
│       ├── data/           # Data access layer
│       │   ├── __init__.py
│       │   └── reader.py   # WHO CSV data reader
│       ├── analysis/       # Analysis functions
│       │   ├── __init__.py
│       │   └── va_processor.py  # VA data processing (Python equivalent of R script)
│       └── agent/          # LangGraph agent
│           ├── __init__.py
│           ├── graph.py    # LangGraph agent definition
│           └── tools.py    # Agent tools
├── examples/               # Example scripts
│   └── run_agent.py       # Example usage
└── Raw_to_CalibratedVA_input_pipeline/  # Original R pipeline (read-only)
    ├── Code/
    │   └── test_insilico_only.R
    └── Data/
        └── all_WHO.csv
```

## Module Responsibilities

### `va_agent.data`
- CSV data reading and validation
- Data access layer for WHO format files

### `va_agent.analysis`
- Data conversion (similar to CrossVA odk2openVA_v151)
- VA analysis functions
- Integration with Python VA libraries

### `va_agent.agent`
- LangGraph agent definition
- Agent tools and state management
- Workflow orchestration

## Coding Standards

- Use `uv` for all package management
- Keep code simple and readable
- Type hints for all functions
- Clear docstrings for public APIs
- Follow PEP 8 style guidelines
