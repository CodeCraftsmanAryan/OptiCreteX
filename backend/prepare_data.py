from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
RAW_FILE = BASE_DIR / "data" / "raw" / "Concrete_Data.xls"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
OUTPUT_FILE = PROCESSED_DIR / "concrete_strength.csv"


def main():
    df = pd.read_excel(RAW_FILE)

    df.columns = [
        "cement",
        "blast_furnace_slag",
        "fly_ash",
        "water",
        "superplasticizer",
        "coarse_aggregate",
        "fine_aggregate",
        "age_days",
        "compressive_strength_mpa",
    ]

    if df.isnull().any().any():
        raise ValueError("Dataset contains missing values.")

    duplicates = df.duplicated().sum()
    if duplicates:
        print(f"Warning: {duplicates} duplicate rows found.")

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTPUT_FILE, index=False)

    print(f"Dataset saved to: {OUTPUT_FILE}")
    print(f"Rows and columns: {df.shape}")
    print(f"Missing values: {df.isnull().sum().sum()}")
    print("\nColumn names:")
    print(df.columns.tolist())
    print("\nFirst 5 rows:")
    print(df.head())


if __name__ == "__main__":
    main()
