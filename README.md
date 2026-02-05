# Monthly Power Generation Aggregation Tools

This folder contains two utility scripts used to process simulated hourly regional load data into monthly datasets suitable for analysis and integration with external datasets (e.g., NBS-style tables).

---

## Folder Structure (Expected)

```
Transmission/
│
├── Load_data/
│   ├── Simulated_hourly_load_output_*/ 
│   │   ├── Region_Year_Month.csv
│   │   └── ...
│   │
├── aggregate_monthly_wide.py
├── stack_year_raw.py
└── README.md
```

The scripts assume:

- Hourly CSV files are stored under `Load_data/` *you should have load_data save in your own computer instead of on github*
- Files follow the naming convention:

```
<Region>_<Year>_<Month>.csv
```

Example:

```
Shandong_2017_1.csv
Liaoning_2012_10.csv
IMAR-E_2015_3.csv
```

Each CSV must contain a column named:

```
value
```

which represents hourly electricity consumption or generation.

---

## 1. aggregate_monthly_wide.py

### Purpose

Aggregates hourly data into **monthly totals** and outputs a **wide-format table** similar to NBS statistical tables.

### Behavior

- Recursively scans all CSV files under `Load_data/`
- Sums the `value` column for each region-year-month file
- Produces:

```
Rows   : YYYY-MM
Columns: Regions
Values : Monthly sum of value
```

Optionally adds a final `sum` row with yearly totals.

### Output Example

| YYYY-MM | 山东 | 河北 | 辽宁 | 吉林 | 黑龙江 |
|---|---|---|---|---|---|
| 2017-12 | ... | ... | ... | ... | ... |
| 2017-11 | ... | ... | ... | ... | ... |
| ... | ... | ... | ... | ... | ... |
| sum | ... | ... | ... | ... | ... |

### Usage

Run from the `Transmission` folder:

```bash
python aggregate_monthly_wide.py
```

Optional arguments:

```bash
python aggregate_monthly_wide.py     --year_start 2017     --year_end 2017     -o monthly_generation_wide.csv
```

Disable sum row:

```bash
python aggregate_monthly_wide.py --no_sum_row
```

---

## 2. stack_year_raw.py

### Purpose

Stacks all hourly CSV files for a specific year into a single file for:

- merging
- debugging
- validation
- downstream processing

This script **does NOT aggregate** values.

### Behavior

- Recursively scans `Load_data/`
- Loads all files matching the selected year
- Adds columns:

```
region
year
month
```

- Keeps all original hourly rows

### Output Example

| region | year | month | day | hour | value |
|---|---|---|---|---|---|
| Shandong | 2017 | 1 | 1 | 1 | ... |
| Shandong | 2017 | 1 | 1 | 2 | ... |
| ... | ... | ... | ... | ... | ... |

### Usage

```bash
python stack_year_raw.py --year 2017
```

Output:

```
raw_2017_all_regions.csv
```

---

## Notes

- Both scripts resolve paths relative to their own location, so they can be run from any working directory.
- Files inside nested subfolders under `Load_data/` are automatically detected.
- Missing months for a region will generate warnings but will not stop execution.

---

## Typical Workflow

1. Convert hourly data to monthly wide table:

```
aggregate_monthly_wide.py
```

2. Stack raw hourly data for validation or merging:

```
stack_year_raw.py --year XXXX
```

---

Maintained for regional electricity load aggregation workflows.
