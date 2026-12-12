import argparse
import json
import re
from pathlib import Path

import pandas as pd

TEXT_COLUMNS = ["complaint_text", "complaint", "narrative", "description"]
DATE_COLUMNS = ["date_received", "date", "received_date"]
STATUS_COLUMNS = ["status", "resolution_status"]
CATEGORY_COLUMNS = ["issue", "category", "complaint_type", "product"]

def find_column(df, candidates):
lookup = {str(col).strip().lower(): col for col in df.columns}
for candidate in candidates:
if candidate in lookup:
return lookup[candidate]
return None

def load_data(path):
path = Path(path)
suffix = path.suffix.lower()

if suffix == ".csv":
    return pd.read_csv(path)

if suffix in [".xlsx", ".xls"]:
    return pd.read_excel(path)

raise ValueError("Supported formats are CSV, XLSX and XLS.")

def classify_severity(text):
text = str(text).lower()

high_terms = [
    "fraud", "unauthorised", "unauthorized", "safety",
    "danger", "threat", "discrimination", "data breach"
]

medium_terms = [
    "refund", "delay", "repeated", "poor service",
    "complaint", "billing", "charged"
]

if any(term in text for term in high_terms):
    return "High"

if any(term in text for term in medium_terms):
    return "Medium"

return "Low"

def classify_sentiment(text):
text = str(text).lower()

negative_terms = [
    "angry", "disappointed", "terrible", "poor",
    "frustrated", "unacceptable", "ignored", "failed",
    "rude", "problem", "late", "waiting"
]

positive_terms = [
    "thank", "helpful", "excellent", "satisfied",
    "resolved", "appreciate", "good"
]

negative_score = sum(term in text for term in negative_terms)
positive_score = sum(term in text for term in positive_terms)

if negative_score > positive_score:
    return "Negative"

if positive_score > negative_score:
    return "Positive"

return "Neutral"

def analyse(path, output_dir):
df = load_data(path)
output_dir = Path(output_dir)
output_dir.mkdir(parents=True, exist_ok=True)

original_rows = len(df)
original_columns = len(df.columns)

text_col = find_column(df, TEXT_COLUMNS)
date_col = find_column(df, DATE_COLUMNS)
status_col = find_column(df, STATUS_COLUMNS)
category_col = find_column(df, CATEGORY_COLUMNS)

missing_before = int(df.isna().sum().sum())
duplicate_rows = int(df.duplicated().sum())

report = {
    "dataset": str(path),
    "total_records": original_rows,
    "total_columns": original_columns,
    "duplicate_rows": duplicate_rows,
    "missing_cells": missing_before,
    "findings": {},
    "limitations": []
}

if text_col:
    df["analysis_sentiment"] = (
        df[text_col].fillna("").apply(classify_sentiment)
    )

    df["analysis_severity"] = (
        df[text_col].fillna("").apply(classify_severity)
    )

    report["findings"]["sentiment"] = (
        df["analysis_sentiment"].value_counts().to_dict()
    )

    report["findings"]["estimated_severity"] = (
        df["analysis_severity"].value_counts().to_dict()
    )
else:
    report["limitations"].append(
        "No recognised complaint text column was found. "
        "Sentiment and text-based severity were not analysed."
    )

if category_col:
    report["findings"]["top_categories"] = (
        df[category_col]
        .fillna("Unknown")
        .astype(str)
        .value_counts()
        .head(10)
        .to_dict()
    )
else:
    report["limitations"].append(
        "No recognised issue or category column was found."
    )

if date_col:
    dates = pd.to_datetime(df[date_col], errors="coerce")
    valid_dates = dates.dropna()

    if not valid_dates.empty:
        monthly = valid_dates.dt.to_period("M").astype(str)
        report["findings"]["monthly_complaints"] = (
            monthly.value_counts().sort_index().to_dict()
        )
    else:
        report["limitations"].append(
            "A date column exists, but no valid dates were found."
        )
else:
    report["limitations"].append(
        "No recognised date column was found. "
        "Time trends were not calculated."
    )

if status_col:
    report["findings"]["status_distribution"] = (
        df[status_col]
        .fillna("Unknown")
        .astype(str)
        .value_counts()
        .to_dict()
    )
else:
    report["limitations"].append(
        "No recognised status column was found."
    )

report["limitations"].append(
    "Sentiment and severity labels are basic keyword-based estimates, "
    "not verified human assessments."
)

report["limitations"].append(
    "Duplicate detection uses exact full-row matches. "
    "Similar complaints may not be identified."
)

report["recommendations"] = [
    "Investigate the most frequently reported complaint categories.",
    "Review unresolved complaints and establish clear follow-up procedures.",
    "Examine recurring issues for possible process or service improvements.",
    "Validate automated severity and sentiment labels before taking action."
]

report_path = output_dir / "complaint_report.json"
clean_path = output_dir / "analysed_complaints.csv"

df.to_csv(clean_path, index=False)

with open(report_path, "w", encoding="utf-8") as file:
    json.dump(report, file, indent=2, ensure_ascii=False)

print(json.dumps(report, indent=2, ensure_ascii=False))
print(f"\nReport saved to: {report_path}")
print(f"Analysed data saved to: {clean_path}")

def main():
parser = argparse.ArgumentParser(
description="Analyse customer complaints across industries."
)

parser.add_argument("input", help="Path to a CSV or Excel complaint file")
parser.add_argument(
    "--output",
    default="output",
    help="Folder for generated reports"
)

args = parser.parse_args()
analyse(args.input, args.output)

if name == "main":
main()
