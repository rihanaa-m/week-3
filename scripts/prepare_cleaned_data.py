"""Build cleaned dataset version for DVC (Task 2)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.data_loader import clean_insurance_data, load_insurance_data, save_cleaned_data


def main() -> None:
    df = load_insurance_data()
    cleaned = clean_insurance_data(df)
    path = save_cleaned_data(cleaned)
    print(f"Saved {len(cleaned):,} rows to {path}")


if __name__ == "__main__":
    main()
