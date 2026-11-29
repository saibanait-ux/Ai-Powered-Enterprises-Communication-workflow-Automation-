from pathlib import Path
import pandas as pd


def generate_report(candidates, output_path):
    """Export screening results to CSV."""

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)

    dataframe = pd.DataFrame(candidates)
    dataframe.to_csv(output, index=False)

    return output
