"""Load all 10 provided CSV datasets and print a quick summary of each."""
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"


def load_all_datasets():
    """Read every numbered CSV (01_... to 10_...) from data/raw into a dictionary."""
    datasets = {}
    for file_path in sorted(RAW_DIR.glob("[0-9][0-9]_*.csv")):
        datasets[file_path.name] = pd.read_csv(file_path)
    return datasets


if __name__ == "__main__":
    datasets = load_all_datasets()
    for name, table in datasets.items():
        print(name)
        print("   shape:", table.shape)
        print("   missing values:", table.isnull().sum().sum())
        print("   duplicate rows:", table.duplicated().sum())
        print("   columns:", list(table.columns))