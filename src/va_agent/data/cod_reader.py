"""Reader for COD (Cause of Death) analysis results from R data files."""

import subprocess
from pathlib import Path
from typing import Any


class CODReader:
    """Reader for openVA COD analysis results stored in .Rdata files.

    This class provides access to real InSilicoVA and InterVA5
    cause-of-death analysis results from the COMSA dataset.
    Uses R subprocess calls to extract data.
    """

    def __init__(self, rdata_path: str | Path) -> None:
        """Initialize the COD data reader.

        Args:
            rdata_path: Path to the .Rdata file containing COD results
        """
        self.rdata_path = Path(rdata_path)
        if not self.rdata_path.exists():
            raise FileNotFoundError(f"Rdata file not found: {self.rdata_path}")

    def _run_r_script(self, r_code: str) -> str:
        """Run R code and return output.

        Args:
            r_code: R code to execute

        Returns:
            String output from R
        """
        try:
            result = subprocess.run(
                ["Rscript", "-e", r_code],
                capture_output=True,
                text=True,
                timeout=30
            )
            if result.returncode != 0:
                raise RuntimeError(f"R script error: {result.stderr}")
            return result.stdout
        except subprocess.TimeoutExpired:
            raise RuntimeError("R script execution timed out")
        except FileNotFoundError:
            raise RuntimeError("R/Rscript not found. Please install R.")

    def get_available_analyses(self) -> list[str]:
        """Get list of available COD analysis objects in the Rdata file.

        Returns:
            List of object names containing analysis results
        """
        r_code = f"""
        load('{self.rdata_path}')
        obj_names <- ls()
        insilico_objs <- obj_names[grepl('Insilico', obj_names)]
        interva_objs <- obj_names[grepl('InterVA', obj_names)]
        cat(paste(c(insilico_objs, interva_objs), collapse=','))
        """
        output = self._run_r_script(r_code)
        return output.strip().split(',') if output.strip() else []

    def get_insilico_csmf(self, age_group: str = "childu5", top_n: int = 10) -> dict[str, Any]:
        """Get InSilicoVA CSMF (Cause-Specific Mortality Fraction) results.

        Args:
            age_group: Age group - "childu5" or "neonate"
            top_n: Number of top causes to return

        Returns:
            Dictionary with CSMF results and metadata
        """
        obj_name = f"codeVAInsilico.{age_group}"

        r_code = f"""
        load('{self.rdata_path}')

        if (!exists('{obj_name}')) {{
            cat('ERROR: Object {obj_name} not found')
            quit(status=1)
        }}

        # Extract CSMF matrix
        csmf <- {obj_name}$csmf

        # Calculate mean CSMF across iterations
        mean_csmf <- colMeans(csmf)

        # Sort by value
        sorted_csmf <- sort(mean_csmf, decreasing=TRUE)

        # Get top N
        top_causes <- head(sorted_csmf, {top_n})

        # Print as CSV format
        cat('cause,csmf\\n')
        for (i in 1:length(top_causes)) {{
            cat(sprintf('%s,%.6f\\n', names(top_causes)[i], top_causes[i]))
        }}

        # Print total on stderr for metadata
        cat(sprintf('TOTAL_DEATHS:%d\\n', length({obj_name}$id)), file=stderr())
        """

        output = self._run_r_script(r_code)

        # Parse CSV output
        lines = output.strip().split('\n')
        if len(lines) < 2:
            return {"error": "No data returned from R"}

        # Skip header
        causes = {}
        for line in lines[1:]:
            if line.strip():
                parts = line.rsplit(',', 1)
                if len(parts) == 2:
                    cause, csmf = parts
                    causes[cause.strip()] = float(csmf)

        return {
            "analysis_type": "InSilicoVA",
            "age_group": age_group,
            "top_causes": causes,
            "object_name": obj_name
        }

    def get_analysis_info(self) -> dict[str, Any]:
        """Get summary information about available COD analyses.

        Returns:
            Dictionary with analysis metadata
        """
        available = self.get_available_analyses()

        info = {
            "rdata_file": str(self.rdata_path),
            "file_size_mb": self.rdata_path.stat().st_size / (1024 * 1024),
            "available_objects": available,
            "insilico_analyses": [obj for obj in available if "Insilico" in obj],
            "interva_analyses": [obj for obj in available if "InterVA" in obj],
        }

        return info

    def get_total_deaths(self, age_group: str = "childu5") -> int:
        """Get total number of deaths analyzed.

        Args:
            age_group: Age group - "childu5" or "neonate"

        Returns:
            Total deaths analyzed
        """
        obj_name = f"codeVAInsilico.{age_group}"

        r_code = f"""
        load('{self.rdata_path}')
        if (exists('{obj_name}')) {{
            cat(length({obj_name}$id))
        }} else {{
            cat('0')
        }}
        """

        output = self._run_r_script(r_code)
        return int(output.strip())
