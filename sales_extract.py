import csv
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
SALES_INPUT_DIR = BASE_DIR / "input"/"sales"


def extract_sales_csvs(SALES_INPUT_DIR: Path = SALES_INPUT_DIR, pattern: str = "*.csv"):
    """Read multiple sales CSV files and attach source metadata."""
    extracted_rows = []
    files = sorted(SALES_INPUT_DIR.glob(pattern))

    if not files:
        raise FileNotFoundError(f"No files matched pattern '{pattern}' in {SALES_INPUT_DIR}")

    for file_path in files:
        with file_path.open("r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                row["source_file"] = file_path.name
                extracted_rows.append(row)

    return extracted_rows, [p.name for p in files]


if __name__ == "__main__":
    rows, files = extract_sales_csvs()
    print(f"Files read ({len(files)}): {files}")
    print(f"Total rows extracted: {len(rows)}")
    if rows:
        print("Sample row:", rows[0])