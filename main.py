
import csv
from pathlib import Path

# Project folders
BASE_DIR = Path(__file__).parent
INPUT_FILE = BASE_DIR / "sample_sales.csv"
OUTPUT_DIR = BASE_DIR / "output"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
# Read the input CSV
with open(INPUT_FILE, "r", newline="", encoding="utf-8-sig") as file:
    reader = csv.DictReader(file)

    if not reader.fieldnames:
        raise ValueError("CSV file has no column headers.")

    # Clean column names
    headers = [h.strip() for h in reader.fieldnames]

    if not {"Product", "Quantity", "Price"}.issubset(headers):
        raise ValueError("CSV must contain Product, Quantity and Price.")

    cleaned_rows = []
    seen = set()
    removed_duplicates = 0
    removed_empty = 0

    for row in reader:
        cleaned = {
            key.strip(): (value or "").strip()
            for key, value in row.items()
            if key is not None
        }

        # Skip empty rows
        if not any(cleaned.values()):
            removed_empty += 1
            continue

        # Remove duplicate records
        row_key = tuple(cleaned.get(h, "") for h in headers)

        if row_key in seen:
            removed_duplicates += 1
            continue

        seen.add(row_key)
        cleaned_rows.append(cleaned)

# Calculate sales report
total_quantity = 0
total_revenue = 0

for row in cleaned_rows:
    quantity = int(row["Quantity"])
    price = float(row["Price"])

    total_quantity += quantity
    total_revenue += quantity * price

# Save cleaned CSV
cleaned_file = OUTPUT_DIR / "cleaned_sales.csv"

with open(cleaned_file, "w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=headers)
    writer.writeheader()
    writer.writerows(cleaned_rows)

# Generate report
report_file = OUTPUT_DIR / "sales_report.txt"

with open(report_file, "w", encoding="utf-8") as file:
    file.write("SALES SUMMARY REPORT\n")
    file.write("====================\n")
    file.write(f"Total records: {len(cleaned_rows)}\n")
    file.write(f"Duplicates removed: {removed_duplicates}\n")
    file.write(f"Empty rows removed: {removed_empty}\n")
    file.write(f"Total quantity sold: {total_quantity}\n")
    file.write(f"Total revenue: Rs. {total_revenue:,.2f}\n")

print("CSV cleaning completed!")
print("Cleaned file:", cleaned_file)
print("Report file:", report_file)
print("Total revenue: Rs.", total_revenue)
