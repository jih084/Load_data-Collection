#!/usr/bin/env python3
import pandas as pd
from pathlib import Path
import re
import argparse

FILENAME_RE = re.compile(r"(.+?)_(\d{4})_(\d{1,2})\.csv$")

def parse_filename(path: Path):
    m = FILENAME_RE.match(path.name)
    if not m:
        return None
    region, year, month = m.groups()
    return region, int(year), int(month)

def script_dir() -> Path:
    return Path(__file__).resolve().parent

def resolve_from_script(p: str) -> Path:
    pth = Path(p)
    return pth if pth.is_absolute() else (script_dir() / pth).resolve()

def main(year: int, input_dir: str, output: str):
    input_dir = resolve_from_script(input_dir)

    frames = []
    seen = {}  # region -> set(months)

    for file in input_dir.rglob(f"*_{year}_*.csv"):
        parsed = parse_filename(file)
        if parsed is None:
            continue

        region, y, month = parsed
        if y != year or not (1 <= month <= 12):
            continue

        df = pd.read_csv(file)

        df.insert(0, "month", month)
        df.insert(0, "year", year)
        df.insert(0, "region", region)

        frames.append(df)
        seen.setdefault(region, set()).add(month)

    if not frames:
        raise SystemExit(f"No matching CSVs found for year={year} under {input_dir}")

    out = pd.concat(frames, ignore_index=True)

    sort_cols = [c for c in ["region", "year", "month", "day", "hour", "hour_full"] if c in out.columns]
    if sort_cols:
        out = out.sort_values(sort_cols).reset_index(drop=True)

    out_path = resolve_from_script(output)
    out.to_csv(out_path, index=False, encoding="utf-8-sig")

    # warning for missing months
    missing_msgs = []
    for region, months in sorted(seen.items()):
        missing = [m for m in range(1, 13) if m not in months]
        if missing:
            missing_msgs.append(f"{region}: missing months {missing}")

    if missing_msgs:
        print("\nWARNING: Some regions are missing month files:")
        for msg in missing_msgs:
            print("  - " + msg)

    print(f"\nSaved → {out_path}")
    print(out.head())

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--year", type=int, required=True)
    ap.add_argument("--input_dir", default="Load_data", help="Default: Load_data next to this script")
    ap.add_argument("-o", "--output", default=None)
    args = ap.parse_args()

    output = args.output or f"raw_{args.year}_all_regions.csv"
    main(args.year, args.input_dir, output)
