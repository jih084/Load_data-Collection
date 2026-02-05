#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Aggregate hourly region_year_month CSVs into a wide monthly table:

Index (rows): YYYY-MM
Columns: regions
Values: sum(value) for that region-month file

- Recursively searches Load_data/
- Outputs wide CSV similar to your screenshot
- Adds optional yearly 'sum' row at bottom
"""

import pandas as pd
from pathlib import Path
import re
import argparse

FILENAME_RE = re.compile(r"(.+?)_(\d{4})_(\d{1,2})\.csv$")

def script_dir() -> Path:
    return Path(__file__).resolve().parent

def resolve_from_script(p: str) -> Path:
    pth = Path(p)
    return pth if pth.is_absolute() else (script_dir() / pth).resolve()

def parse_filename(path: Path):
    m = FILENAME_RE.match(path.name)
    if not m:
        return None
    region, year, month = m.groups()
    return region, int(year), int(month)

def ym(year: int, month: int) -> str:
    return f"{year:04d}-{month:02d}"

def main(input_dir: str, year_start: int, year_end: int, output_csv: str, add_sum_row: bool):
    input_dir = resolve_from_script(input_dir)
    out_path = resolve_from_script(output_csv)

    rows = []
    for file in input_dir.rglob("*.csv"):
        parsed = parse_filename(file)
        if parsed is None:
            continue
        region, year, month = parsed
        if not (year_start <= year <= year_end):
            continue
        if not (1 <= month <= 12):
            continue

        try:
            df = pd.read_csv(file)
        except Exception as e:
            print(f"Skip {file}: {e}")
            continue

        if "value" not in df.columns:
            print(f"Skip {file}: missing column 'value'")
            continue

        total = pd.to_numeric(df["value"], errors="coerce").sum(skipna=True)
        rows.append({"ym": ym(year, month), "region": region, "total": total})

    if not rows:
        raise SystemExit(f"No valid region_year_month CSVs found under {input_dir}")

    long = pd.DataFrame(rows)

    wide = (
        long.pivot_table(index="ym", columns="region", values="total", aggfunc="sum")
            .reset_index()
    )

    # sort like screenshot: newest month first
    wide = wide.sort_values("ym", ascending=False).reset_index(drop=True)

    # add sum row at bottom (like screenshot)
    if add_sum_row:
        sum_row = {"ym": "sum"}
        for col in wide.columns:
            if col == "ym":
                continue
            sum_row[col] = pd.to_numeric(wide[col], errors="coerce").sum(skipna=True)
        wide = pd.concat([wide, pd.DataFrame([sum_row])], ignore_index=True)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    wide.to_csv(out_path, index=False, encoding="utf-8-sig")
    print(f"Saved → {out_path}")
    print(wide.head(15))

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--input_dir", default="Load_data", help="Default: Load_data next to this script (recursive)")
    ap.add_argument("--year_start", type=int, default=2011)
    ap.add_argument("--year_end", type=int, default=2023)
    ap.add_argument("-o", "--output", default="monthly_generation_wide.csv")
    ap.add_argument("--no_sum_row", action="store_true", help="Disable bottom 'sum' row")
    args = ap.parse_args()

    main(
        input_dir=args.input_dir,
        year_start=args.year_start,
        year_end=args.year_end,
        output_csv=args.output,
        add_sum_row=not args.no_sum_row
    )
