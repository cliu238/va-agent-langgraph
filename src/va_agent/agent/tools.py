"""Tools for the VA agent to interact with WHO data and analysis."""

from pathlib import Path
from typing import Annotated

from langchain_core.tools import tool

from va_agent.data import WHODataReader
from va_agent.analysis import VAProcessor


# Default data path - can be overridden
DEFAULT_DATA_PATH = Path(__file__).parent.parent.parent.parent / \
    "Raw_to_CalibratedVA_input_pipeline" / "Data" / "all_WHO.csv"


@tool
def get_data_info() -> str:
    """Get basic information about the WHO verbal autopsy dataset.

    Returns:
        String with dataset information including size, columns, and file details.
    """
    try:
        reader = WHODataReader(DEFAULT_DATA_PATH)
        info = reader.get_data_info()

        result = f"""WHO Verbal Autopsy Dataset Information:
- File: {info['file_path']}
- Total Records: {info['total_rows']:,}
- Total Fields: {info['total_columns']}
- File Size: {info['file_size_mb']:.2f} MB

This dataset contains verbal autopsy interviews in WHO 2016 format.
"""
        return result
    except Exception as e:
        return f"Error accessing data: {str(e)}"


@tool
def read_data_sample(num_rows: Annotated[int, "Number of rows to read"] = 10) -> str:
    """Read a sample of rows from the WHO dataset.

    Args:
        num_rows: Number of rows to read (default: 10, max: 100)

    Returns:
        String with sample data summary
    """
    try:
        # Limit to reasonable size
        num_rows = min(num_rows, 100)

        reader = WHODataReader(DEFAULT_DATA_PATH)
        data = reader.read_subset(start=0, limit=num_rows)

        result = f"""Read {len(data)} rows from WHO dataset.

Key fields present:
- Death ID: {'deathid' in data.columns}
- Age fields: {sum(1 for col in data.columns if 'age' in col.lower())} fields
- Symptom fields (id10*): {sum(1 for col in data.columns if col.startswith('id10'))} fields

Sample record IDs: {', '.join(str(x) for x in data['deathid'].head(3).tolist() if 'deathid' in data.columns)}

The data includes demographic information, symptom indicators, and interview metadata.
"""
        return result
    except Exception as e:
        return f"Error reading data sample: {str(e)}"


@tool
def get_column_list() -> str:
    """Get the list of all column names in the WHO dataset.

    Returns:
        String listing key column categories
    """
    try:
        reader = WHODataReader(DEFAULT_DATA_PATH)
        columns = reader.get_column_names()

        # Categorize columns
        age_cols = [c for c in columns if 'age' in c.lower()]
        symptom_cols = [c for c in columns if c.startswith('id10')]
        admin_cols = [c for c in columns if c in [
            'deathid', 'submissiondate', 'starttime', 'endtime'
        ]]

        result = f"""WHO Dataset Column Structure:

Total Columns: {len(columns)}

Administrative fields ({len(admin_cols)}):
{', '.join(admin_cols[:10])}

Age-related fields ({len(age_cols)}):
{', '.join(age_cols[:10])}...

Symptom indicator fields ({len(symptom_cols)}):
{', '.join(symptom_cols[:20])}...
(and {len(symptom_cols) - 20} more)

The dataset follows WHO 2016 verbal autopsy format specification.
"""
        return result
    except Exception as e:
        return f"Error getting column list: {str(e)}"


@tool
def analyze_va_data(
    num_records: Annotated[int, "Number of records to analyze"] = 10
) -> str:
    """Analyze verbal autopsy data and generate cause-of-death insights.

    This tool reads WHO format data and performs analysis similar to the
    InSilicoVA algorithm from the R script.

    Args:
        num_records: Number of records to analyze (default: 10, max: 1000)

    Returns:
        String with analysis results including top causes of death
    """
    try:
        # Limit to reasonable size
        num_records = min(num_records, 1000)

        reader = WHODataReader(DEFAULT_DATA_PATH)
        data = reader.read_data(nrows=num_records)

        processor = VAProcessor(data)

        # Run simulated COD analysis
        result = processor.simulate_cod_analysis(n_records=len(data))

        output = f"""Verbal Autopsy Analysis Results:

{result.summary}

Top Causes of Death (Cause-Specific Mortality Fraction):
"""
        for cause, fraction in result.top_causes.items():
            output += f"  - {cause}: {fraction*100:.1f}%\n"

        output += f"""
Records analyzed: {result.analyzed_records} of {result.total_records} total

Validation Status:
- Has Death ID: {result.metadata['validation']['has_deathid']}
- Has Age Fields: {result.metadata['validation']['has_age_fields']}
- Data Completeness: {100 - result.metadata['validation']['null_percentage']:.1f}%

Note: This is a Python-based analysis. For production VA algorithms,
consider integrating with openVA, InSilicoVA, or InterVA5 packages.
"""
        return output
    except Exception as e:
        return f"Error analyzing VA data: {str(e)}"


@tool
def get_demographic_summary(num_records: Annotated[int, "Number of records"] = 100) -> str:
    """Get demographic summary of deaths in the dataset.

    Args:
        num_records: Number of records to analyze (default: 100)

    Returns:
        String with demographic breakdown
    """
    try:
        num_records = min(num_records, 5000)

        reader = WHODataReader(DEFAULT_DATA_PATH)
        data = reader.read_data(nrows=num_records)

        processor = VAProcessor(data)
        demo_summary = processor.get_demographic_summary()

        result = f"""Demographic Summary (first {num_records} records):

Total Deaths: {demo_summary['total_deaths']}
"""
        # Add age group info if available
        for key in ['isneonatal', 'ischild', 'isadult']:
            if key in demo_summary:
                result += f"{key.replace('is', '').title()}: {demo_summary[key]}\n"

        return result
    except Exception as e:
        return f"Error getting demographic summary: {str(e)}"


@tool
def get_data_quality_report(num_records: Annotated[int, "Number of records"] = 1000) -> str:
    """Generate a data quality report for the WHO dataset.

    Args:
        num_records: Number of records to assess (default: 1000)

    Returns:
        String with data quality metrics
    """
    try:
        num_records = min(num_records, 5000)

        reader = WHODataReader(DEFAULT_DATA_PATH)
        data = reader.read_data(nrows=num_records)

        processor = VAProcessor(data)
        quality_report = processor.get_data_quality_report()

        result = f"""Data Quality Report (first {num_records} records):

Total Records: {quality_report['total_records']}
Total Fields: {quality_report['total_fields']}

Field Completeness:
"""
        for field, completeness in quality_report['completeness'].items():
            result += f"  - {field}: {completeness}% complete\n"

        return result
    except Exception as e:
        return f"Error generating quality report: {str(e)}"


# Export all tools
TOOLS = [
    get_data_info,
    read_data_sample,
    get_column_list,
    analyze_va_data,
    get_demographic_summary,
    get_data_quality_report,
]
